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

--------------------------------------------------
# **CHECK-IN #2**
CPSC 410 - Advance Software Engineering

Members: Hansel Poe - Yujie Chen - Jason Zhao - Leo Shang - Rigo Santoso

## **DSL: PyDepend**

### **Modular design for the software system: what is the input, output of each component? Who is responsible for each component? Do you want to be jointly responsible for some components?**

**Parser:**
* **Input**:  text containing our program 
* **Output**: AST Representation of the program (a tree-like structure)

**Static Checker:**
* **Input**: AST Representation
* **Output**: Stop program if there is a syntax error and outputs explanation message

**Evaluator:**
* **Input**: AST representation 
* **Output**: List of User Constraints

**Metadata Cache:**
* **Input**: List of User Constraints
* **Output**: Complete List of Constraints

**Constraint Solver:**
* **Input**: Complete List of Constraints
* **Output**: list of conflicts/Ok message + explanation for conflicts

### **What is the data at each interface point? Are there invariants over the data other than the class structure?**

**Parser:**
* **Data Formats**: AST structure with tree Nodes represent statements (set, require, solve, etc), while leaves represent identifies, literals, versions and expressions.
* **Invariants**: AST to DSL Grammar, No malformed tokens or illegal syntax.

**Static Checker**:
* **Data Formats**: Semantic & Syntax checked AST structure
* **Invariants**: Function constructs have correct argument types, version constraints have failed formats, control flow (if, for) operate on valid expressions and there are no type mismatches.

**Evaluator**:
* **Data Formats**: A structured representation (object/json) of the python, constraints/relaxed, required packages and their versions.
* **Invariants**: Mutable states are always updated, all constraints refer to valid packages and versions and no contradictory constraints exist.
  
**Metadata Cache**:
* **Data Formats**: Dependency requirements for each version added to previous structured representation alongside their package versions.
* **Invariants**: All dependencies comes from PyPI cache API, each package version has a complete dependency list, and all version constraints are standardized

**Constraint** **Solver**:
* **Data Formats**: A valid solution or a conflict report with explanations depending on the given input.
* **Invariants**: If status shows ok, all constraints and dependencies are satisfied, if status is conflict, at least one constraint is not satisfied. Explanation are given depending on dependency conflicts. Solver results are deterministic based on input.

### **How will you be able to build component X independently? Can you write tests for component X independently of its dependent components?**

We will agree as a team on the types and interfaces shared between components first, so each module has a clear contract (exact input/output shapes) and can be implemented without waiting on other parts of the pipeline. This lets us build component X independently by coding only against the interface. If X depends on an earlier stage, we can supply mock outputs. We can write tests for component X independently by creating unit tests. If the component relies on data from another component then we can mock the data/ inputs. This allows us to create small, independent and stable unit tests that will just test the component. Once the components that component X relies on or affects are implemented, we can create integration tests to verify how they interact and ensure the components work correctly together.

### **Who will be responsible for writing which tests, and when (will the same people write the tests as the code)?**

**Individual Component Testing**
Each Team member is responsible for implementing and maintaining tests for components or modules that they develop. This will ensure that every piece of functionality is correct at the unit and component level. Basically each coder must test out their own code :).

**Integration and Group Testing**
Integration testing will be conducted collaboratively by the team. We will jointly design and execute integration test cases to verify that components work well together and requirements are met. This more collaborative approach will help identify interface issues and unexpected interactions that would not appear during isolated component testing.

### **Are there design or other project tasks (possibly including team management), other than these components, that need to be assigned/completed?**
* UI design have not been finalized. (GUI or Text based)
* No set version control for the environment
* Missing grammar and language final specification.


### **Roadmap/timeline(s) for what should be done when, and how you will synchronise/check-in with each other to make sure progress is on-track. Talk clearly with your team members about your expectations for communication and progress, and what you will do as a team if someone falls behind.**


### **Roadmap**

**Week 3 - Check in 2**
**Deadline:** Jan 23, 2026
**Focus:** Planning & Structure
* Finalized DSL idea, use-case, and features
* Defined syntax and semantics
* Divided responsibilities among team members
* Set up Git workflow and modules


**Week 4 - Check in 3**
**Deadline:** Jan 30, 2026
**Focus:** Core Implementation and First User Study.
**Goals:**
* Implement core parts of the DSL
* Conduct first task-driven user study
**Tasks:**
* Build parser and basic interpreter
* Implement main language features
* Add domain-specific constructs
* Write initial tests
* Run first user study and collect feedback
* Revise language design based on feedback


**Week 5 - Check in 4**
**Deadline:** Feb 6 2026
**Focus:** Implementation
**Goals:**
* Complete language implementation
* Improve reliability and usability

**Tasks:**
* Build parser and basic interpreter
* Implement main language features
* Add domain-specific constructs
* Write initial tests
* Run first user study and collect feedback
* Revise language design based on feedback


**Week 6 - Check in 5**
**Deadline:** Feb 6 2026
**Focus:** Final Evaluation and Video Start
**Goals:**
* Evaluate the complete DSL
* Start Video Submission
**Tasks:**
* Conduct second user study
* Analyze results and reflect on effectiveness
* Make final improvements to the language
* Summarize findings and limitations

**Deliverable:** Final evaluation and refined implementation.

### **Team Charter**
**Communication and Synchronization**
The team will maintain regular communication to ensure that progress remains aligned with project goals and timelines. We will hold brief weekly check-ins to review completed tasks, discuss challenges, and plan upcoming work. In addition, team members will communicate ongoing updates through shared collaboration tools (e.g., messaging platforms and version control systems) to provide visibility into individual progress.


**Expectations for Progress and Accountability**
* Each team member is expected to:
* Be able to define their tasks and deliverables
* Provide timely updates on progress and potential blockers.
* Meet agreed-upon deadlines or proactively notify the team if delays are expected.


**Monitoring and Adjustment**
* Progress will be tracked using milestones. If a team member falls behind schedule, the team will address the issue collaboratively by:
* Identifying the root cause of the delay.
* Redistributing tasks or providing technical support where necessary.
* Adjusting timelines or priorities to minimize impact on overall project delivery to meet deadlines with the best product possible.


**Team Response to Delays**
Tthe team will focus on problem-solving and support. We will encourage open communication so that issues are raised early, allowing the team to respond quickly and maintain steady progress toward project objectives.


### **Progress So Far:**
Ideation, Grammars and basic planning is completed, implementation is beginning.
