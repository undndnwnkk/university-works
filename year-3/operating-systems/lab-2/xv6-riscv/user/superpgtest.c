#include "kernel/types.h"
#include "kernel/riscv.h"
#include "kernel/memlayout.h"
#include "user/user.h"

#define MB (1024 * 1024)

void
fail(char *name, char *msg)
{
  printf("superpgtest: %s FAILED: %s\n", name, msg);
  exit(1);
}

void
ok(char *name)
{
  printf("superpgtest: %s OK\n", name);
}

int
issuper(uint64 va)
{
  uint64 base = SUPERPGROUNDDOWN(va);
  uint64 first = pgpte((void *)base);

  if ((first & PTE_V) == 0)
    return 0;
  for (uint64 p = base; p < base + SUPERPGSIZE; p += PGSIZE) {
    if (pgpte((void *)p) != first)
      return 0;
  }
  return 1;
}

void
supercheck(char *name, uint64 va)
{
  uint64 pte = pgpte((void *)va);

  if (!issuper(va))
    fail(name, "not a superpage");
  if ((pte & PTE_R) == 0 || (pte & PTE_W) == 0 || (pte & PTE_U) == 0)
    fail(name, "wrong permissions");
}

int
countsuper(uint64 start, uint64 end)
{
  int n = 0;

  for (uint64 p = SUPERPGROUNDUP(start); p + SUPERPGSIZE <= end;
       p += SUPERPGSIZE) {
    if (issuper(p))
      n++;
  }
  return n;
}

void
fill(uint64 start, uint64 end, int salt)
{
  for (uint64 p = PGROUNDUP(start); p < end; p += PGSIZE)
    *(uint64 *)p = p + salt;
}

void
verify(char *name, uint64 start, uint64 end, int salt)
{
  for (uint64 p = PGROUNDUP(start); p < end; p += PGSIZE) {
    if (*(uint64 *)p != p + salt)
      fail(name, "wrong value in memory");
  }
}

void
verifyzero(char *name, uint64 start, uint64 end)
{
  for (uint64 p = PGROUNDUP(start); p < end; p += PGSIZE) {
    if (*(uint64 *)p != 0)
      fail(name, "new memory is not zero");
  }
}

uint64
grow(char *name, int n)
{
  char *p = sbrk(n);

  if (p == SBRK_ERROR)
    fail(name, "sbrk failed");
  return (uint64)p;
}

void
test_small(void)
{
  char *name = "small";
  uint64 start = grow(name, MB);
  uint64 a = PGROUNDUP(start);

  if (countsuper(start, start + MB) != 0)
    fail(name, "superpage for small sbrk");
  if (pgpte((void *)a) == pgpte((void *)(a + PGSIZE)))
    fail(name, "expected regular pages");
  fill(start, start + MB, 1);
  verify(name, start, start + MB, 1);
  sbrk(-MB);
  ok(name);
}

void
test_basic(void)
{
  char *name = "basic";
  uint64 start = grow(name, 8 * MB);
  uint64 end = start + 8 * MB;
  uint64 first = SUPERPGROUNDUP(start);

  for (uint64 p = first; p + SUPERPGSIZE <= end; p += SUPERPGSIZE)
    supercheck(name, p);
  if (countsuper(start, end) < 3)
    fail(name, "too few superpages");
  fill(start, end, 1);
  verify(name, start, end, 1);
  sbrk(-8 * MB);
  if (pgpte((void *)first) != 0)
    fail(name, "superpage not unmapped");
  ok(name);
}

void
test_fork(void)
{
  char *name = "fork";
  uint64 start = grow(name, 8 * MB);
  uint64 end = start + 8 * MB;
  int pid, status;

  fill(start, end, 2);
  pid = fork();
  if (pid < 0)
    fail(name, "fork failed");
  if (pid == 0) {
    for (uint64 p = SUPERPGROUNDUP(start); p + SUPERPGSIZE <= end;
         p += SUPERPGSIZE)
      supercheck(name, p);
    verify(name, start, end, 2);
    fill(start, end, 3);
    verify(name, start, end, 3);
    exit(0);
  }
  wait(&status);
  if (status != 0)
    fail(name, "child failed");
  verify(name, start, end, 2);
  sbrk(-8 * MB);
  ok(name);
}

void
test_shrink(void)
{
  char *name = "shrink";
  uint64 start = grow(name, 8 * MB);
  uint64 end = start + 8 * MB;
  uint64 last = SUPERPGROUNDDOWN(end) - SUPERPGSIZE;
  uint64 middle = last + 3 * PGSIZE;
  int pid, status;

  fill(start, end, 4);

  sbrk(-(end - middle));
  supercheck(name, last);
  verify(name, start, middle, 4);

  grow(name, end - middle);
  supercheck(name, last);
  verify(name, start, middle, 4);
  verifyzero(name, middle, end);

  sbrk(-(end - last));
  if (pgpte((void *)last) != 0)
    fail(name, "superpage not unmapped");
  verify(name, start, last, 4);

  pid = fork();
  if (pid < 0)
    fail(name, "fork failed");
  if (pid == 0) {
    *(char *)last = 1;
    exit(0);
  }
  wait(&status);
  if (status == 0)
    fail(name, "freed memory is still accessible");

  sbrk(-(last - start));
  ok(name);
}

void
test_leak(void)
{
  char *name = "leak";
  int pid, status;

  for (int i = 0; i < 40; i++) {
    uint64 start = grow(name, 8 * MB);
    uint64 end = start + 8 * MB;
    if (countsuper(start, end) < 3)
      fail(name, "superpages leaked");
    pid = fork();
    if (pid < 0)
      fail(name, "fork failed");
    if (pid == 0) {
      if (countsuper(start, end) < 3)
        exit(1);
      exit(0);
    }
    wait(&status);
    if (status != 0)
      fail(name, "superpages leaked in child");
    sbrk(-8 * MB);
  }
  ok(name);
}

void
test_exhaust(void)
{
  char *name = "exhaust";
  int size = (NSUPERPAGES + 4) * SUPERPGSIZE;
  uint64 start = grow(name, size);
  uint64 end = start + size;
  int pid, status;

  if (countsuper(start, end) != NSUPERPAGES)
    fail(name, "expected all superpages to be used");
  fill(start, end, 5);
  verify(name, start, end, 5);

  pid = fork();
  if (pid < 0)
    fail(name, "fork failed");
  if (pid == 0) {
    if (countsuper(start, end) != 0)
      exit(1);
    verify(name, start, end, 5);
    exit(0);
  }
  wait(&status);
  if (status != 0)
    fail(name, "child did not fall back to regular pages");
  sbrk(-size);

  start = grow(name, size);
  end = start + size;
  if (countsuper(start, end) != NSUPERPAGES)
    fail(name, "superpages were not returned to the pool");
  sbrk(-size);
  ok(name);
}

void
test_borrow(void)
{
  char *name = "borrow";
  int size = (NSUPERPAGES + 4) * SUPERPGSIZE;
  int pid, status;
  uint64 start;

  pid = fork();
  if (pid < 0)
    fail(name, "fork failed");
  if (pid == 0) {
    int pages = 0;
    while (sbrk(PGSIZE) != SBRK_ERROR)
      pages++;
    if (pages <= (SUPERBASE - KERNBASE) / PGSIZE)
      exit(1);
    exit(0);
  }
  wait(&status);
  if (status != 0)
    fail(name, "regular allocator did not use superpage memory");

  start = grow(name, size);
  if (countsuper(start, start + size) != NSUPERPAGES)
    fail(name, "superpages were not reassembled");
  sbrk(-size);
  ok(name);
}

void
showtable(void)
{
  uint64 cur = (uint64)sbrk(0);

  sbrklazy(SUPERPGROUNDUP(cur) - cur);
  sbrk(2 * SUPERPGSIZE + 3 * PGSIZE);
  vmprint();
}

int
main(int argc, char *argv[])
{
  if (argc > 1 && strcmp(argv[1], "print") == 0) {
    showtable();
    exit(0);
  }
  test_small();
  test_basic();
  test_fork();
  test_shrink();
  test_leak();
  test_exhaust();
  test_borrow();
  printf("superpgtest: ALL TESTS PASSED\n");
  exit(0);
}
