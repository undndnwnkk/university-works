#include "kernel/types.h"
#include "user/user.h"

#define RUNS 6

struct layout {
  uint64 code;
  uint64 data;
  uint64 stack;
  uint64 heap;
};

int global = 42;
char *names[] = {"zero", "one", "two"};

int
add(int a, int b)
{
  return a + b;
}

int
sub(int a, int b)
{
  return a - b;
}

int (*ops[])(int, int) = {add, sub};

void
getlayout(struct layout *l)
{
  volatile int local = 0;

  l->code = (uint64)getlayout;
  l->data = (uint64)&global;
  l->stack = (uint64)&local;
  l->heap = (uint64)sbrk(0);
}

void
show(char *who, struct layout *l)
{
  printf("%s: code %p data %p stack %p heap %p\n", who, (void *)l->code,
         (void *)l->data, (void *)l->stack, (void *)l->heap);
}

void
fail(char *msg)
{
  printf("aslrtest: %s FAILED\n", msg);
  exit(1);
}

void
test_reloc(void)
{
  if (strcmp(names[1], "one") != 0 || strcmp(names[2], "two") != 0)
    fail("reloc (string table)");
  if (ops[0](2, 3) != 5 || ops[1](5, 3) != 2)
    fail("reloc (function table)");
  printf("aslrtest: reloc OK\n");
}

void
test_fork(void)
{
  struct layout parent, child;
  int fds[2];

  getlayout(&parent);
  if (pipe(fds) < 0)
    fail("pipe");
  int pid = fork();
  if (pid < 0)
    fail("fork");
  if (pid == 0) {
    getlayout(&child);
    write(fds[1], &child, sizeof(child));
    exit(0);
  }
  close(fds[1]);
  if (read(fds[0], &child, sizeof(child)) != sizeof(child))
    fail("fork (read)");
  close(fds[0]);
  wait(0);
  show("parent", &parent);
  show("child ", &child);
  if (parent.code != child.code || parent.data != child.data ||
      parent.stack != child.stack || parent.heap != child.heap)
    fail("fork (layouts differ)");
  printf("aslrtest: fork OK\n");
}

void
runchild(struct layout *l)
{
  int fds[2];
  char *argv[] = {"aslrtest", "dump", 0};

  if (pipe(fds) < 0)
    fail("pipe");
  int pid = fork();
  if (pid < 0)
    fail("fork");
  if (pid == 0) {
    close(1);
    dup(fds[1]);
    close(fds[0]);
    close(fds[1]);
    exec("/aslrtest", argv);
    exit(1);
  }
  close(fds[1]);
  if (read(fds[0], l, sizeof(*l)) != sizeof(*l))
    fail("exec (read)");
  close(fds[0]);
  wait(0);
}

int
differ(uint64 *v)
{
  for (int i = 1; i < RUNS; i++)
    if (v[i] != v[0])
      return 1;
  return 0;
}

void
test_exec(void)
{
  struct layout l[RUNS];
  uint64 code[RUNS], stack[RUNS], heap[RUNS];

  for (int i = 0; i < RUNS; i++) {
    runchild(&l[i]);
    show("exec  ", &l[i]);
    if (l[i].data - l[i].code != l[0].data - l[0].code)
      fail("exec (code/data offset changed)");
    code[i] = l[i].code;
    stack[i] = l[i].stack - l[i].code;
    heap[i] = l[i].heap - l[i].stack;
  }
  if (!differ(code))
    fail("exec (code not randomized)");
  if (!differ(stack))
    fail("exec (stack not randomized)");
  if (!differ(heap))
    fail("exec (heap not randomized)");
  printf("aslrtest: exec OK\n");
}

int
main(int argc, char *argv[])
{
  struct layout l;

  if (argc > 1 && strcmp(argv[1], "dump") == 0) {
    getlayout(&l);
    write(1, &l, sizeof(l));
    exit(0);
  }
  if (argc > 1 && strcmp(argv[1], "show") == 0) {
    getlayout(&l);
    show("aslrtest", &l);
    exit(0);
  }
  test_reloc();
  test_fork();
  test_exec();
  printf("aslrtest: ALL TESTS PASSED\n");
  exit(0);
}
