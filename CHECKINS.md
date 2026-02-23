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

- Declare Python environments and package version constraints
- Use a cached dependency database
- Automatically find a compatible set of package versions
- Resolve conflicts by relaxing constraints using control flow
- Visually graph dependencies between package versions through a text format

**Expected User Group & Possible Use Case:**

- Software Engineers // to quickly test if a package works in a python version or if the environment is compatible.
- Data Scientist // To test combinations of PyTorch, Tensor Flow, Numpy, etc to find a working setup asap.
- DevOps // Increase efficiency in the creation of environment in python-based servers or ci/cd pipeline to ensure compatibility before a deployment.
- Education Instructors // Makes it easier to teach software engineering concepts such as version control in package management programs in an easily understandable language (DSL)

#### **What are the 2-3 rich language features of your DSL? A rich language feature should be more complex than a choice in a set (e.g., the ability to choose between colours for a title is not a “rich” feature). Examples include: mutable state, functions, conditionals, loops, recursion, complex data types, etc. What customisation will each feature enable? Which features can be combined to interact in useful or creative ways?**

**Note:** for those in parentheses, please refer to the Syntax (DSL Grammar below)

**1. Mutable State - Environment & Constraints**

The DSL maintains a mutable environment state in the form of (ctx) that stores Python versions, package requirements and constraints. Statements like require and relax will incrementally update this state. This mutable state will allow our DSL to model real-world dependency resolution where constraints might change in response to “conflicts”.

**User-based Customizations:**

- Users can progressively strengthen or weaken dependency constraints
- The same environment can be reused or modified to do multiple solving attempts
- Enables experimentation without remaking development environments

**2. Conditionals - Conflict Control Flow**

The DSL supports conditionals (if r.) that branch executions based on the result of a dependency resolution. This will allow the DSL to reason better on its own outputs, making the environment handled to be more dynamic at the wish of the user.

**User-based Customization:**

- Users can define custom strategies for specific conflicts
- Different actions can be taken depending on the output of another solution/output.

**3. Loops - Iterative Solving and Exploration**

The DSL supports Loops (like for v in versions) to allow users to iterate over multiple Python versions or configurations on a dependency. Repeatedly running the “solver”. This allows larger scale exploration of the environment configuration in a more compact way.

**User-based Customization:**

- Test the same dependency constraints under many different versions of python.
- Systematically explore multiple combinations to find the best working environment.
- Automate or condense repetitive resolution task in the DSL.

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

- The control flow of using PyDepend to debug the dependency conflicts
- Use PyPI metadata to build the cached JSON dependency graph of package versions, constraints, and Python version requirements that PyDepend queries during solving.
- Design the solver result structure and conflict explanation
- Design the semantics of relax() and the solving algorithm

---

# **CHECK-IN #2**

CPSC 410 - Advance Software Engineering
Members: Hansel Poe - Yujie Chen - Jason Zhao - Leo Shang - Rigo Santoso

## **DSL: PyDepend**

### **Modular design for the software system: what is the input, output of each component? Who is responsible for each component? Do you want to be jointly responsible for some components?**

**Parser:**

- **Input**: text containing our program
- **Output**: AST Representation of the program (a tree-like structure)

**Static Checker:**

- **Input**: AST Representation
- **Output**: Stop program if there is a syntax error and outputs explanation message

**Evaluator:**

- **Input**: AST representation
- **Output**: List of User Constraints

**Metadata Cache:**

- **Input**: List of User Constraints
- **Output**: Complete List of Constraints

**Constraint Solver:**

- **Input**: Complete List of Constraints
- **Output**: list of conflicts/Ok message + explanation for conflicts

### **What is the data at each interface point? Are there invariants over the data other than the class structure?**

**Parser:**

- **Data Formats**: AST structure with tree Nodes represent statements (set, require, solve, etc), while leaves represent identifies, literals, versions and expressions.
- **Invariants**: AST to DSL Grammar, No malformed tokens or illegal syntax.

**Static Checker**:

- **Data Formats**: Semantic & Syntax checked AST structure
- **Invariants**: Function constructs have correct argument types, version constraints have failed formats, control flow (if, for) operate on valid expressions and there are no type mismatches.

**Evaluator**:

- **Data Formats**: A structured representation (object/json) of the python, constraints/relaxed, required packages and their versions.
- **Invariants**: Mutable states are always updated, all constraints refer to valid packages and versions and no contradictory constraints exist.

**Metadata Cache**:

- **Data Formats**: Dependency requirements for each version added to previous structured representation alongside their package versions.
- **Invariants**: All dependencies comes from PyPI cache API, each package version has a complete dependency list, and all version constraints are standardized

**Constraint** **Solver**:

- **Data Formats**: A valid solution or a conflict report with explanations depending on the given input.
- **Invariants**: If status shows ok, all constraints and dependencies are satisfied, if status is conflict, at least one constraint is not satisfied. Explanation are given depending on dependency conflicts. Solver results are deterministic based on input.

### **How will you be able to build component X independently? Can you write tests for component X independently of its dependent components?**

We will agree as a team on the types and interfaces shared between components first, so each module has a clear contract (exact input/output shapes) and can be implemented without waiting on other parts of the pipeline. This lets us build component X independently by coding only against the interface. If X depends on an earlier stage, we can supply mock outputs. We can write tests for component X independently by creating unit tests. If the component relies on data from another component then we can mock the data/ inputs. This allows us to create small, independent and stable unit tests that will just test the component. Once the components that component X relies on or affects are implemented, we can create integration tests to verify how they interact and ensure the components work correctly together.

### **Who will be responsible for writing which tests, and when (will the same people write the tests as the code)?**

**Individual Component Testing**
Each Team member is responsible for implementing and maintaining tests for components or modules that they develop. This will ensure that every piece of functionality is correct at the unit and component level. Basically each coder must test out their own code :).

**Integration and Group Testing**
Integration testing will be conducted collaboratively by the team. We will jointly design and execute integration test cases to verify that components work well together and requirements are met. This more collaborative approach will help identify interface issues and unexpected interactions that would not appear during isolated component testing.

### **Are there design or other project tasks (possibly including team management), other than these components, that need to be assigned/completed?**

- UI design have not been finalized. (GUI or Text based)
- No set version control for the environment
- Missing grammar and language final specification.

### **Roadmap/timeline(s) for what should be done when, and how you will synchronise/check-in with each other to make sure progress is on-track. Talk clearly with your team members about your expectations for communication and progress, and what you will do as a team if someone falls behind.**

### **Roadmap**

**Week 3 - Check in 2**
**Deadline:** Jan 23, 2026
**Focus:** Planning & Structure

- Finalized DSL idea, use-case, and features
- Defined syntax and semantics
- Divided responsibilities among team members
- Set up Git workflow and modules

**Week 4 - Check in 3**
**Deadline:** Jan 30, 2026
**Focus:** Core Implementation and First User Study.
**Goals:**

- Implement core parts of the DSL
- Conduct first task-driven user study
  **Tasks:**
- Build parser and basic interpreter
- Implement main language features
- Add domain-specific constructs
- Write initial tests
- Run first user study and collect feedback
- Revise language design based on feedback

**Week 5 - Check in 4**
**Deadline:** Feb 6 2026
**Focus:** Implementation
**Goals:**

- Complete language implementation
- Improve reliability and usability

**Tasks:**

- Build parser and basic interpreter
- Implement main language features
- Add domain-specific constructs
- Write initial tests
- Run first user study and collect feedback
- Revise language design based on feedback

**Week 6 - Check in 5**
**Deadline:** Feb 6 2026
**Focus:** Final Evaluation and Video Start
**Goals:**

- Evaluate the complete DSL
- Start Video Submission
  **Tasks:**
- Conduct second user study
- Analyze results and reflect on effectiveness
- Make final improvements to the language
- Summarize findings and limitations

**Deliverable:** Final evaluation and refined implementation.

### **Team Charter**

**Communication and Synchronization**
The team will maintain regular communication to ensure that progress remains aligned with project goals and timelines. We will hold brief weekly check-ins to review completed tasks, discuss challenges, and plan upcoming work. In addition, team members will communicate ongoing updates through shared collaboration tools (e.g., messaging platforms and version control systems) to provide visibility into individual progress.

**Expectations for Progress and Accountability**

- Each team member is expected to:
- Be able to define their tasks and deliverables
- Provide timely updates on progress and potential blockers.
- Meet agreed-upon deadlines or proactively notify the team if delays are expected.

**Monitoring and Adjustment**

- Progress will be tracked using milestones. If a team member falls behind schedule, the team will address the issue collaboratively by:
- Identifying the root cause of the delay.
- Redistributing tasks or providing technical support where necessary.
- Adjusting timelines or priorities to minimize impact on overall project delivery to meet deadlines with the best product possible.

**Team Response to Delays**
Tthe team will focus on problem-solving and support. We will encourage open communication so that issues are raised early, allowing the team to respond quickly and maintain steady progress toward project objectives.

### **Progress So Far:**

Ideation, Grammars and basic planning is completed, implementation is beginning.

---

# **Check-In 3**

CPSC 410 - Advance Software Engineering
Members: Hansel Poe - Yujie Chen - Jason Zhao - Leo Shang - Rigo Santoso

## **DSL: PyDepend**

**Explain a mockup of your concrete language design (as used for your first user study), including descriptions of both the syntax and what is meant to happen.
Include the example snippets you used in your user study, and their outputs.**

#### **In English | Variables and Assignment**

**set**

```
set ctx = env(python="3.11")
set r = analyze(ctx)
set versions = ["3.9", "3.10", "3.11", "3.12"]
```

**Set can be used in three ways**

- To set a variable to an environment
- To set a variable to the output of analyze
- To set a variable to an array of string (versions)

#### **Environment Mutation**

**+=**

To add to

**ctx += require("numpy", ">=1.26,<2.0")**

Packages are assigned priority based on the order in which they are added. Packages added earlier have higher priority and are less likely to be altered when resolve or delete is run to fix conflicts.

**resolve(env, conflicts, strat)**

Resolve an array of packages that have conflicts (conflicts) from an environment (env) according to strat. It should accept r.conflicts where r = analyze(env).
strat:

- ‘soft’: resolve will not delete any package, only relax package versions
- ‘hard’ (default): resolve will first try to relax packages, but will delete packages if necessary

It will modify packages from lowest priority to highest until all conflicts are resolved.
Note that after calling resolve, there may still be conflicts . The user should call solve again to check for new conflicts.

- Will mutate env

**delete(env, list)**
Removes an array of packages (list) from an environment (env).

- Will mutate env

#### _Environment States_

```
version(ctx, “numpy”) = “>3.17
has(ctx, “numpy)
Domain-Specific Actions
require(pkg, version)
Adds package version constraint.
```

#### **Solving Dependencies**

**r.ok**

whether the analyze succeeded

**r.conflicts**

An array of conflicting packages that need to be resolved or deleted. Each package will have a priority
Ordered by priority (a field in the package). Priority will be determined by order the package was added
If there are no conflicts then it will be an empty array

#### **Conditionals**

```
if condition { ... }
if condition { ... } else { ... }
If (A AND B) { … } else { . . .}
if (version(ctx, “numpy”) = “>3.17) {...} else {...}
if (has(ctx, “numpy)) {...} else {...}
```

Conditions are expressions that evaluate to true or false, commonly:

- **r.ok**
- **not r.ok**

**Negation**

```
not <value>
```

Will mostly be used to negate r.ok in order to find if there's a conflict

**Loops**

```
for v in versions { ... }
```

**Where versions has been defined before with**

```
set versions = [“3.9”, “4.0”]
```

**Outputs**

PyDepend provides built-in inspection and export commands:

**show expr**

Prints a value to the console (used for logging or debugging).

**output(env)**

Exports the environment as a configuration file (e.g., a TOML file).

**outputTree(env)**
Displays the dependency tree for the environment.

#### **String addition**

"Done!" + " it" + " yay"
Will result in “Done! it yay”

**Example**

#### Create an environment with Python 3.11

```
set ctx = env(python="3.11")\
```

#### Add some package requirements

```
ctx += require("numpy", ">=1.26,<2.0")
ctx += require("pandas", ">=2.0")
```

#### Solve and check result

```
set r = analyze(ctx)
if r.ok {
    show "initial analyze: ok"
    show r.conflicts #[]
    output(ctx)
    outputTree(ctx)
} else {
    show "initial analyze: conflict"
}
```

#### Add a conflicting requirement (toy solver detects "CONFLICT" substring)

```
ctx += require("torch", "2.5") #creates a conflict from sub dependencies of numpy
set r = analyze(ctx)

if not r.ok {
    resolve(ctx, r.conflicts) #r.conflicts is an array of conflicts ordered by priority
    set r = analyze(ctx)

    if (version(ctx, “numpy”) = “>3.17) {...} else {...}
    if (has(ctx, “numpy)) {...} else {...}
    show "after resolve:"
    show r.ok # true (sometimes)
}
```

#### Iterate over Python versions

```
show "Testing across Python versions:"
set versions = ["3.9", "3.10", "3.11", "3.12"]
for v in versions {
    set e = env(python=v)
    e += require("numpy", ">=1.26,<2.0")
    set r2 = analyze(e)
    show v + " " + r2.ok
    if not r2.ok {
	delete(e, r2.conflicts)
    } else {
      output(e)
      outputTree(e)
    }
}

show "Done!" + "it" + "yay"
```

### Notes about your first user study.

**What did they find easy/difficult? and What did you learn from your user(s)?**

The first user we interviewed had programming experience in python which aligned with our intended target audience. The participant was asked to read and work through example snippets written in the language and explain what they believed each part of the program was doing.
The user found it pretty easy to understand the DSL grammar and functionality of the program. His previous experience with python helped with this because some ideas like loops, conditionals carry over. This reinforced our assumption that targeting users with existing coding experience makes the DSL more approachable and reduces the learning curve.
However, some function names were not immediately self-explanatory. In these cases, the participant required additional clarification to fully understand the intended behavior. Once examples and brief explanations were provided, the participant was able to reason correctly about the language and its execution.

**Is there anything you would have done differently? Can this be done for your final user study?**

I believe that the user study was a bit too guided. While this helped ensure the participant understood the language, it limited insight into how they would naturally approach and reason about the DSL on their own. Given more time, the participant could have explored the language independently and revealed more about their thought process, misunderstandings, and assumptions.
One specific improvement would have been to encourage a think-aloud approach, where the participant verbalizes their reasoning while reading and using the language. This would have provided clearer insight into how function names, program flow, and outputs are interpreted without external explanation.
These changes can be implemented for the final user study. These changes are easy to implement and will be helpful for testing the finished program.

**What changes to your language design have you made so far, or are considering?**

Renamed functions to be more self-explanatory. The user study showed that unclear function names created confusion even when the syntax itself felt familiar. We updated names so they better reflect the exact behavior of each operation.

Simplified the overall program flow to reduce manual steps. Originally, the user had to repeatedly run the program, inspect output, modify the code, and run again to resolve conflicts. We changed the flow so the system handles most conflict resolution automatically, which improves usability and reduces required user input.
Added more human-readable outputs for understanding dependencies. We introduced or expanded functions that summarize the environment and display dependency relationships in ways that are easier for users to interpret (rather than only showing raw solver results).
Added TOML export so results are practically usable. Instead of the DSL being only a “conflict fixer,” it can now output a usable TOML configuration file so users can directly apply the resolved dependency set in a real project.

**How does this affect the example snippets you include here?**

The example we provided is the updated version. We had to change parts of the user flow, with how users will find conflicts and resolve them. We also had to change the wording and some syntax so that it better reflected their functions. We also added better outputs in the example so that users can have usable outputs at the end.

**Any changes to your project timeline/plan that you need to make?**

We didn’t make any changes to the timeline because while there had to be some changes, we were still able to follow the timeline.

**Are there new tests you can write now, based on your current project status?**

Yes, we can start writing tests on the language features.

**How can your snippets be made into unit tests, and for which component(s)?**

**Our tests can be divided into the following components:**

General language features:

```
set
string addition,  "Done!" + "it" + "yay"
Lists, set versions = [“3.9”, “4.0”]
Environment (ctx) mutation, which includes:
env(python=version constraints)
require(package, version constraints)
delete(env,list)
Resulting object r, including:
analyze(ctx)
r.ok
r.conflicts
Conflict resolution functions:
resolve(env, conflicts)
Control flow logic:
if
for
Output functions:
output(env)
outputTree(env)
show expr
```

**What about planned error handling in your components? Tests for these?**

Our design doesn’t throw an error so far, but we may add exception handling for special cases.

# **CHECK-IN #4**

CPSC 410 - Advance Software Engineering
Members: Hansel Poe - Yujie Chen - Jason Zhao - Leo Shang - Rigo Santoso

## **DSL: PyDepend**

**Status of implementation.**

**Component-wise progress**: Parser (grammar, ast) are completed.

**Which tests are passing, and which not?**: All of them

**Which extra tests still need to be written/made?**: None

**Plans for final user study.**

Are there any major differences from the previous one? If so, what are the reasons? Make sure to find suitable users (different from the first study!)

Yes, there are some differences that we are doing for the studies. We are currently building the modules for our prototype that can serve as our near to final prototype, that can hopefully be used intuitively alongside some documentation on our DSL syntax and capabilities. We have implemented the previous user studies’ concerns to our design including simplified names, streamlined overall program flow and readable outputs. So on our next user study, we will further evaluate whether the DSL is easier to use or understandable for more technical orientated people by providing them with the program with less direct guidance with the hope that our DSL is now more understandable and simplified for the user.

**Planned timeline for the remaining days.**

Plans for integration/end-to-end testing. Be sure to test for smooth error-handling (as well as expected results working). Make sure to schedule some time for bug-fixing!

**Feb 6th - Feb 13th**

**Goal**: Achieve minimal end-to-end prototype

- Implement Evaluation for the AST and handle all mutable state
- Implement the constraint solver
- Connect all components to a final end-to-end pipeline

**Feb 13th - Feb 22nd (Deadline)(Reading Week)**

**Goal:** Stabilize version and prepare or final evaluation

- Fix bugs and improve error handling
- Add and test human readable outputs (check how useful they are)
- Prepare a video for usage examples.

# **Check-in 5 Report Items**

## Status of User Study

**Participants**

We conducted the second user study with one new participant, different from the first study. The participant:

- Has programming experience
- Does not regularly manage Python dependency graphs manually
- Was unfamiliar with our DSL beforehand

**Format**

Unlike the first (guided) study, this one was task-driven and minimally guided, following a think-aloud protocol.

We provided:

- A short DSL reference sheet (syntax + key constructs)
- No explanation of internal implementation
- No live clarification during execution unless completely blocked

**Tasks Given**

The participant was asked to:

1. Create a Python 3.11 environment

2. Add two package requirements

3. Run analyze

4. Interpret r.ok and r.conflicts

5. Resolve conflicts using resolve

6. Export the environment using output

7. Iterate across multiple Python versions using a for loop

**Observations**

What went well:
- Control flow (if, for) was immediately understood.

- The priority system (order of addition) was understandable.

- Human readable outputs improved clarity significantly compared to the earlier prototype.

- The participant completed all tasks successfully

What had minor difficulties

- Interpreting TOML output required brief clarification (not a DSL issue, but tooling familiarity).

- Understanding the difference between analyze and resolve required careful reading of documentation.

---

## Are There Any Last Changes to Your Design, Implementation, or Tests?

- There are still portions that are not fully implemented:
  - Final implementation of `resolve` logic as it currently uses two strategies, soft and hard resolve
  - Possibly add some improved conflict detection
    - Can help with outputs

---

## Plans for Final Video (Possible Draft Version)

1. **Short introduction to the problem**
2. **Overview of the PyDepend DSL documentation**
3. **Live demo**
   - Create the environment
   - Add requirements
   - Analyze
   - Show the conflicts
   - Resolve the conflicts
4. **Architecture overview**
   - ANTLR parsers
   - AST
   - Visitor evaluator

- A draft video will be created first to evaluate video length and audio clarity.

---

## Who Is Responsible for the Rest?

**Jason**

Implement improved conflict detection inside AnalyzeCall

Define clear conflict reporting structure

Improve r.conflicts data clarity

Add unit tests specifically for:

- Version incompatibilities

- Python version mismatches

**Hansel**

Finalize ResolveStmt implementation

Clearly separate:

- Soft resolve strategy

- Hard resolve strategy

**Leo**

Improve error handling across:

- Invalid DSL syntax

- Invalid Python versions

Complete the video:

- Script, recording, slides presentation


**Rigo**

Expand test coverage across:

- Control flow

- Multiple Python version iteration

- Improve GUI for errors


**Yujie**

- Help with Jason with his tasks

Improve error handling for:

- Invalid loops
 

Team members will also review code accordingly.


---

## Planned Timeline for the Remaining Days

### What Is Left to Do?

- `ResolveStmt` (Not implemented)
- Conflict detection in `AnalyzeCall`
- More error handling
- More tests

---

### Day 1–2

- Implement conflict detection logic
- Implement resolve strategies
- Continue testing

### Day 3

- Finalize tests
- Improve error handling

### Day 4

- Possible improvements to GUI

### Day 5

- Record draft video and review it
- Potentially finish full video

### Before Break

- Final submission
