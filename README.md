# University Works

Lab assignments from my Software Engineering degree at [ITMO University](https://en.itmo.ru/), Saint Petersburg.
Three years of coursework, from first Java programs to patching an operating system kernel.

Reports, notebooks and most per-lab READMEs are in Russian, the language they were submitted in.

## Contents

- [Year 1](#year-1): [Programming](#programming)
- [Year 2](#year-2): [Web Programming](#web-programming) · [Algorithms](#algorithms-and-data-structures) · [Computational Mathematics](#computational-mathematics)
- [Year 3](#year-3): [Operating Systems](#operating-systems) · [Information Systems](#information-systems) · [Artificial Intelligence](#artificial-intelligence-systems) · [Data Analysis](#data-analysis) · [Computer Graphics](#computer-graphics) · [Software Architecture](#software-architecture)
- [Running the labs](#running-the-labs)

Folders follow the pattern `year-N/subject/lab-N`. Lab numbers match the course numbering, so some subjects have gaps.

## Year 1

### Programming

| Lab | What it is | Stack |
|---|---|---|
| [lab-2](year-1/programming/lab-2) | Pokémon battle simulation, an exercise in inheritance and polymorphism | Java |
| [lab-5](year-1/programming/lab-5) | Command-line manager for a collection of flats, stored in JSON | Java, Gson |
| [lab-6](year-1/programming/lab-6) | The same application split into a client and a server talking over UDP | Java, NIO, Maven, Log4j |
| [lab-7](year-1/programming/lab-7) | Adds PostgreSQL storage, user accounts and password hashing | Java, JDBC, PostgreSQL |

## Year 2

### Web Programming

All four labs solve one task, checking whether a point falls inside a given area, each time on a different stack.

| Lab | What it is | Stack |
|---|---|---|
| [lab-1](year-2/web-programming/lab-1) | FastCGI server behind Apache httpd | Java, FastCGI, JavaScript |
| [lab-2](year-2/web-programming/lab-2) | MVC application on servlets and JSP | Jakarta Servlet, JSP |
| [lab-3](year-2/web-programming/lab-3) | JSF application with a database and metrics | JSF, PrimeFaces, PostgreSQL, WildFly, Prometheus |
| [lab-4](year-2/web-programming/lab-4) | Single-page application with a REST API and JWT authentication | Angular, Jakarta EE, Hibernate, PostgreSQL |

### Algorithms and Data Structures

[C++ solutions](year-2/algorithms) to contest problems.

| File | Idea |
|---|---|
| [square_string.cpp](year-2/algorithms/square_string.cpp) | Check whether a string is some string repeated twice |
| [cars.cpp](year-2/algorithms/cars.cpp) | Optimal replacement: evict the item needed furthest in the future |
| [goblins_and_queues.cpp](year-2/algorithms/goblins_and_queues.cpp) | Queue with insertion into the middle |
| [memory_manager.cpp](year-2/algorithms/memory_manager.cpp) | Simulation of a memory allocator |
| [min_on_segment.cpp](year-2/algorithms/min_on_segment.cpp) | Sliding window minimum with a monotonic deque |
| [amateur_agronomist.cpp](year-2/algorithms/amateur_agronomist.cpp) | Two pointers, *unfinished* |

### Computational Mathematics

| Lab | What it is | Stack |
|---|---|---|
| [lab-1](year-2/computational-math/lab-1) | Iterative solver for systems of linear equations with a diagonal dominance check | Java |

## Year 3

### Operating Systems

| Lab | What it is | Stack | Report |
|---|---|---|---|
| [lab-1](year-3/operating-systems/lab-1) | Benchmark of sequential and random file access through `read`/`lseek` and `mmap`, with confidence intervals | C, Bash, Python | [PDF](year-3/operating-systems/lab-1/report/report.pdf) |
| [lab-2](year-3/operating-systems/lab-2) | 2 MB huge pages in the xv6 kernel ([kernel diff](https://github.com/undndnwnkk/university-works/commit/9ae760e442d955eaf0297105321355001f1cc1a7)) | C, RISC-V, QEMU | [PDF](year-3/operating-systems/lab-2/report/report.pdf) |
| [lab-3](year-3/operating-systems/lab-3) | Address space layout randomization (ASLR) in xv6 ([kernel diff](https://github.com/undndnwnkk/university-works/commit/4d6cc0afddf6c5ce2096a683bfb0fc296b10aee2)) | C, RISC-V, QEMU | [PDF](year-3/operating-systems/lab-3/report/report.pdf) |

Labs 2 and 3 are built on the course fork [secs-dev/xv6-riscv](https://github.com/secs-dev/xv6-riscv) of MIT's xv6 (MIT license). The diffs above show only my changes.

### Information Systems

[labs-1-3](year-3/information-systems/labs-1-3) is one web application for managing routes that grew over three labs:

1. CRUD for routes and locations, live updates over WebSocket, Flyway migrations. See the [lab 1 report](year-3/information-systems/labs-1-3/docs/lab1-report.pdf).
2. Bulk import from JSON in a single transaction, import history, authentication, protection against concurrent edits (tested with JMeter).
3. HikariCP connection pool, Ehcache as a second-level JPA cache, imported files stored in MinIO consistently with the database. See the [lab 3 report](year-3/information-systems/labs-1-3/docs/lab3-report.md).

Stack: Jakarta EE 10, Hibernate, PostgreSQL, WildFly, MinIO, Docker.

![Route management interface](year-3/information-systems/labs-1-3/docs/ui-render.png)

### Artificial Intelligence Systems

The machine learning models in labs 3–6 are written from scratch, using only NumPy and Pandas.

| Lab | What it is | Stack | Report |
|---|---|---|---|
| [lab-1](year-3/artificial-intelligence/lab-1) | Knowledge base and ontology about video games | Prolog, Protégé (OWL) | [PDF](year-3/artificial-intelligence/lab-1/report/report.pdf) |
| [lab-2](year-3/artificial-intelligence/lab-2) | Game recommender that queries an ontology | Python | [PDF](year-3/artificial-intelligence/lab-2/report/report.pdf) |
| [lab-3](year-3/artificial-intelligence/lab-3) | Linear regression by ordinary least squares | Python, NumPy | [PDF](year-3/artificial-intelligence/lab-3/report/report.pdf) |
| [lab-4](year-3/artificial-intelligence/lab-4) | k-nearest neighbours classifier | Python, NumPy | [Notebook](year-3/artificial-intelligence/lab-4/report.ipynb) |
| [lab-5](year-3/artificial-intelligence/lab-5) | Multiway decision tree (C4.5) with ROC and PR curves | Python, NumPy | [Notebook](year-3/artificial-intelligence/lab-5/report.ipynb) |
| [lab-6](year-3/artificial-intelligence/lab-6) | Logistic regression: gradient descent, mini-batch SGD and Newton's method | Python, NumPy | [Notebook](year-3/artificial-intelligence/lab-6/report.ipynb) |

### Data Analysis

One project on the Credit Score Classification dataset, split into three labs.

| Lab | What it is | Stack |
|---|---|---|
| [lab-1](year-3/data-analysis/lab-1/lr1_credit_score_preprocessing.ipynb) | Data cleaning and feature preparation | Pandas |
| [lab-2](year-3/data-analysis/lab-2/lr2_credit_score_eda.ipynb) | Exploratory analysis, hypothesis tests, visualization | Pandas, SciPy, Seaborn |
| [lab-3](year-3/data-analysis/lab-3/lr3_credit_score_modeling.ipynb) | Model comparison. The best one, a random forest, reaches macro-F1 0.70 on unseen customers against a 0.23 baseline | scikit-learn |

### Computer Graphics

Done together with a groupmate.

| Lab | What it is | Stack | Report |
|---|---|---|---|
| [lab-4](year-3/computer-graphics/lab-4) | Reconstructing light spectra from colours, with a GUI | Python, NumPy, Tkinter | [PDF](year-3/computer-graphics/lab-4/report/report.pdf) |
| [lab-5](year-3/computer-graphics/lab-5) | Ray tracer with its own BVH, reflection, refraction and shadows | Python, Numba, Embree | [PDF](year-3/computer-graphics/lab-5/report/report.pdf) |

![Room scene rendered by the ray tracer](year-3/computer-graphics/lab-5/report/room.png)

### Software Architecture

| Lab | What it is | Stack | Report |
|---|---|---|---|
| [lab-1](year-3/software-architecture/lab-1) | UML model of a power bank rental service: 13 diagrams, from use cases to deployment | PlantUML, LaTeX | [PDF](year-3/software-architecture/lab-1/report/report.pdf) |
| [lab-2](year-3/software-architecture/lab-2) | GoF and GRASP patterns applied to practical scenarios, with their limitations | LaTeX | [PDF](year-3/software-architecture/lab-2/report/report.pdf) |

## Running the labs

Run the commands from the folder of the lab. If a lab has its own README, start there.

| Labs | Command |
|---|---|
| Programming 6, 7 | `mvn package` (JDK 17). Lab 7 also needs a PostgreSQL database `lab_07` on `localhost:5432`; the repository has no schema script for it |
| Web 1 | `docker compose up --build`, then open <http://localhost:8080> |
| Web 3 | `mvn package && docker compose up --build` |
| Web 4 | `./gradlew war` in `backend` (JDK 21), then `docker compose up --build` in the lab folder, then `npm install && npm start` in `frontend` |
| Algorithms | `g++ -std=c++20 cars.cpp -o cars && ./cars` |
| Operating Systems 2, 3 | `make qemu` in `xv6-riscv`. Needs a RISC-V toolchain and QEMU, both included in the `docker.io/vityamand/xv6` image |
| Information Systems | `docker compose up --build`, then open <http://localhost:8080/routes/> |
| Artificial Intelligence 2–6 | `python3 -m unittest -v` runs the tests |
| Data Analysis | Notebooks are saved with their output. To re-run lab 3, run lab 1 first: it generates the cleaned tables |
| Computer Graphics | `pip install -r requirements.txt`, then `python app.py` (lab 4) or `python main.py scenes/room.json` (lab 5) |

Passwords in the Compose files and Dockerfiles are placeholders for local use.
