// Physical memory allocator, for user processes,
// kernel stacks, page-table pages,
// and pipe buffers. Allocates whole 4096-byte pages.

#include "types.h"
#include "param.h"
#include "memlayout.h"
#include "spinlock.h"
#include "riscv.h"
#include "defs.h"

void freerange(void *pa_start, void *pa_end);

extern char end[]; // first address after kernel.
                   // defined by kernel.ld.

struct run {
  struct run *next;
};

struct {
  struct spinlock lock;
  struct run *freelist;
} kmem;

struct chunk {
  struct run *freelist;
  int nfree;
  int split;
};

struct {
  struct spinlock lock;
  struct run *freelist;
  struct chunk chunks[NSUPERPAGES];
} superkmem;

static struct chunk *
getchunk(void *pa)
{
  return &superkmem.chunks[((uint64)pa - SUPERBASE) / SUPERPGSIZE];
}

static void
pushpage(struct chunk *c, void *pa)
{
  struct run *r = (struct run *)pa;

  r->next = c->freelist;
  c->freelist = r;
  c->nfree++;
}

static void
splitsuperpage(void)
{
  char *mem = (char *)superkmem.freelist;
  struct chunk *c;

  if (mem == 0)
    return;
  superkmem.freelist = superkmem.freelist->next;
  c = getchunk(mem);
  c->split = 1;
  c->freelist = 0;
  c->nfree = 0;
  for (char *p = mem; p < mem + SUPERPGSIZE; p += PGSIZE)
    pushpage(c, p);
}

static struct run *
popsplitpage(void)
{
  for (int i = 0; i < NSUPERPAGES; i++) {
    struct chunk *c = &superkmem.chunks[i];
    if (c->split && c->freelist) {
      struct run *r = c->freelist;
      c->freelist = r->next;
      c->nfree--;
      return r;
    }
  }
  return 0;
}

static void *
kallocfromsuper(void)
{
  struct run *r;

  acquire(&superkmem.lock);
  r = popsplitpage();
  if (r == 0) {
    splitsuperpage();
    r = popsplitpage();
  }
  release(&superkmem.lock);
  return (void *)r;
}

static void
kfreetosuper(void *pa)
{
  struct chunk *c = getchunk(pa);
  struct run *r;

  acquire(&superkmem.lock);
  pushpage(c, pa);
  if (c->nfree == SUPERPGSIZE / PGSIZE) {
    c->split = 0;
    c->freelist = 0;
    c->nfree = 0;
    r = (struct run *)SUPERPGROUNDDOWN((uint64)pa);
    r->next = superkmem.freelist;
    superkmem.freelist = r;
  }
  release(&superkmem.lock);
}

void
kinit()
{
  uint64 p;

  initlock(&kmem.lock, "kmem");
  initlock(&superkmem.lock, "superkmem");
  freerange(end, (void *)SUPERBASE);
  for (p = SUPERBASE; p < PHYSTOP; p += SUPERPGSIZE)
    superfree((void *)p);
}

void
freerange(void *pa_start, void *pa_end)
{
  char *p;
  p = (char *)PGROUNDUP((uint64)pa_start);
  for (; p + PGSIZE <= (char *)pa_end; p += PGSIZE)
    kfree(p);
}

// Free the page of physical memory pointed at by pa,
// which normally should have been returned by a
// call to kalloc().  (The exception is when
// initializing the allocator; see kinit above.)
void
kfree(void *pa)
{
  struct run *r;

  if (((uint64)pa % PGSIZE) != 0 || (char *)pa < end || (uint64)pa >= PHYSTOP)
    panic("kfree");

  // Fill with junk to catch dangling refs.
  memset(pa, 1, PGSIZE);

  if ((uint64)pa >= SUPERBASE) {
    kfreetosuper(pa);
    return;
  }

  r = (struct run *)pa;

  acquire(&kmem.lock);
  r->next = kmem.freelist;
  kmem.freelist = r;
  release(&kmem.lock);
}

// Allocate one 4096-byte page of physical memory.
// Returns a pointer that the kernel can use.
// Returns 0 if the memory cannot be allocated.
void *
kalloc(void)
{
  struct run *r;

  acquire(&kmem.lock);
  r = kmem.freelist;
  if (r)
    kmem.freelist = r->next;
  release(&kmem.lock);

  if (r == 0)
    r = kallocfromsuper();

  if (r)
    memset((char *)r, 5, PGSIZE); // fill with junk
  return (void *)r;
}

void
superfree(void *pa)
{
  struct run *r;

  if (((uint64)pa % SUPERPGSIZE) != 0 || (uint64)pa < SUPERBASE ||
      (uint64)pa >= PHYSTOP)
    panic("superfree");

  memset(pa, 1, SUPERPGSIZE);

  r = (struct run *)pa;

  acquire(&superkmem.lock);
  r->next = superkmem.freelist;
  superkmem.freelist = r;
  release(&superkmem.lock);
}

void *
superalloc(void)
{
  struct run *r;

  acquire(&superkmem.lock);
  r = superkmem.freelist;
  if (r)
    superkmem.freelist = r->next;
  release(&superkmem.lock);

  if (r)
    memset((char *)r, 5, SUPERPGSIZE);
  return (void *)r;
}
