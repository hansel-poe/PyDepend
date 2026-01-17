Use this file to commit information clearly documenting your check-ins' content. If you want to store more information/details besides what's required for the check-ins that's fine too. Make sure that your TA has had a chance to sign off on your check-in each week (before the deadline); typically you should discuss your material with them before finalizing it here.

# **CHECK-IN #1**
CPSC 410 - Advance Software Engineering

Members: Hansel Poe - Yujie Chen - Jason Zhao - Leo Shang - Rigo Santoso

## **DSL: PyDepend**

#### **Provide a brief description of your planned DSL:**
We plan to build a domain-specific language that allows users to define Python packages and version constraints, automatically fetch dependency metadata from PyPI, and interactively manage those dependencies. The DSL will support editing and updating versions, detecting conflicts, and maintaining a clear view of dependencies. 

**What is the high-level purpose of your DSL? What kind of users is it aimed at? What will it enable users to do?**

This DSL will allow the simplification and automation of the process to create compatible Python environments by handling dependencies & version conflicts. Users can declare their environment requirements, where the DSL can handle the dependency resolution with the help of python api (PyPI) to ensure a python environment’s compatibility with minimal manual effort.

**This DSL allows users to:**
* Declare Python environments and package version constraints
* Use a cached dependency database
* Automatically find a compatible set of package versions
* Resolve conflicts by relaxing constraints using control flow
* Visually graph dependencies between package versions through a text format

**Expected User Group & Possible Use Case:**
* Software Engineers // to quickly test if a package works in a python version or if the environment is compatible.
* Data Scientist // To test combinations of PyTorch, Tensor Flow, Numpy, etc to find a working setup asap.
* DevOps // Increase efficiency in the creation of environment in python-based servers or ci/cd pipeline to ensure compatibility before a deployment.
* Education Instructors // Makes it easier to teach software engineering concepts such as version control in package management programs in an easily understandable language (DSL)

#### **What are the 2-3 rich language features of your DSL? A rich language feature should be more complex than a choice in a set (e.g., the ability to choose between colours for a title is not a “rich” feature). Examples include: mutable state, functions, conditionals, loops, recursion, complex data types, etc. What customisation will each feature enable? Which features can be combined to interact in useful or creative ways?**

**Note:** for those in parentheses, please refer to the Syntax (DSL Grammar below) 

**1. Mutable State - Environment & Constraints**

The DSL maintains a mutable environment state in the form of (ctx) that stores Python versions, package requirements and constraints. Statements like require and relax will incrementally update this state. This mutable state will allow our DSL to model real-world dependency resolution where constraints might change in response to “conflicts”.

**User-based Customizations:**
* Users can progressively strengthen or weaken dependency constraints
* The same environment can be reused or modified to do multiple solving attempts
* Enables experimentation without remaking development environments


**2. Conditionals - Conflict Control Flow**

The DSL supports conditionals (if r.) that branch executions based on the result of a dependency resolution. This will allow the DSL to reason better on its own outputs, making the environment handled to be more dynamic at the wish of the user.

**User-based Customization:**
* Users can define custom strategies for specific conflicts
* Different actions can be taken depending on the output of another solution/output.

**3. Loops - Iterative Solving and Exploration**

The DSL supports Loops (like for v in versions) to allow users to iterate over multiple Python versions or configurations on a dependency. Repeatedly running the “solver”. This allows larger scale exploration of the environment configuration in a more compact way.

**User-based Customization:**
* Test the same dependency constraints under many different versions of python.
* Systematically explore multiple combinations to find the best working environment.
* Automate or condense repetitive resolution task in the DSL.

**Example snippets of your DSL that illustrate at least each rich language feature, and any interesting interaction between those.**

**Syntax (DSL Grammar – Informal)**
```
program     ::= { statement }
statement   ::= set | require | relax | solve | if | for | print
set         ::= "set" IDENT "=" expr
require     ::= IDENT "+=" "require(" STRING "," RANGE ")"
relax       ::= IDENT "+=" "relax(" STRING "," RANGE ")"
solve       ::= "set" IDENT "=" "solve(" IDENT ")"
if          ::= "if" expr block
for         ::= "for" IDENT "in" list block
print       ::= "print" expr
```

**Example**

```
set versions = ["3.9", "3.10", "3.11"]

for v in versions {
    set ctx = env(python=v)

    ctx += require("torch", ">=2.1")
    ctx += require("numpy", "==2.0")

    set r = solve(ctx)

    if r.conflict {
        ctx += relax("numpy", "<2.0")
        r = solve(ctx)
    }

    if r.ok {
        print "Python " + v + " works with:"
        print r.plan
    }
}
```

#### **What are some domain-specific elements in your DSL?**

**1. Environmental Objects (env)**
Represents a Python run time configuration that encapsulates all package requirements and constraints into a single mutable object (ctx). This is a domain-specific model because it models the Python environment directly, not its generic state.

**2. Package Constraints (Require and Relax)**
Require can add strict dependency constraints, while relax can weaken existing constraints to resolve conflicts.

**3. Dependency Solver (solve)**
Computes a compatible set of package versions based on the current environments and returns a structured result that shos domain specific outcomes. Abstracts dependency-resolution logic into a DSL construct.

**4. Solver Output Checks (r.ok, r.conflict)**
Allows the program to reason and categorize dependency result outcomes that enables domain control flow based on success or failure for the environment’s resolution.

#### **Note any important changes/feedback from TA discussion.**
We need to be careful with the graph structure of python dependencies in case it takes too much time or gets too complex. 

#### **Note any planned follow-up tasks or features still to design**
* The control flow of using PyDepend to debug the dependency conflicts
* Use PyPI metadata to build the cached JSON dependency graph of package versions, constraints, and Python version requirements that PyDepend queries during solving.
* Design the solver result structure and conflict explanation
* Design the semantics of relax() and the solving algorithm


	
