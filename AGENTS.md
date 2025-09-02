# Software Development Rules and Best Practices

## Tests

Tests should be repeatable.   

Tests must be independent.  

Tests should be fast.  

Tests need to be readable.  

Each test should contain one assert.  

Objects and Data Structures

Prefer non-static methods over static methods.   

It is better to have many functions rather than passing code into a single function to select a behaviour.  

A base class should not know anything about its derivatives.  

Objects should have a small number of instance variables.  

Objects and data structures must do one thing and should be  small.  

Avoid hybrid structures that are half object and half data.  

Prefer data structures when appropriate.  

Hide internal structure.  

## Source Code Structure

Do not break indentation.   

Use white space to associate related things and disassociate weakly related ones.  

Do not use horizontal alignment.  

Keep lines short.  

Place functions in a downward direction.  

Similar functions should be close to each other.  

Dependent functions should also be close.  

Related code should appear vertically dense.  

Separate concepts vertically.  

## Comments

Use comments as a warning of consequences.   

Use them for clarification of code and as an  explanation of intent.  

Do not comment out code; simply remove it.  

Do not use closing brace comments.  

Avoid adding obvious noise or being  redundant.  

Always try to explain yourself in code.  

## Functions

Do not use flag arguments. Instead, split the method into several independent methods.   

Functions should have no side effects.  

Prefer fewer arguments.  

Use descriptive names.  

Functions must do one thing and be  small.  

## Names

Avoid encodings; do not add prefixes or type information.   

Replace magic numbers with named constants.  

Use searchable names.  

Use pronounceable names.  

Make meaningful distinctions.  

Choose descriptive and unambiguous names.  

## Understandability

Avoid negative conditionals.   

Avoid logical dependency. Do not write methods that only work correctly because they depend on something else in the same class.  

Prefer dedicated value objects over primitive types.  

Encapsulate boundary conditions by processing them in one place, as they are difficult to keep track of.  

Use explanatory variables.  

Be consistent. If you do something a certain way, do all similar things in the same way.  

## Design

Follow the Law of Demeter. A class should only know its direct dependencies.   

Use dependency injection.  

Prevent over-configurability.  

Separate multi-threading code.  

Prefer  polymorphism over if/else or switch/case statements.  

Keep  configurable data at high levels.  

## General Principles

Always find the  root cause of a problem.   

Follow the  Boy Scout Rule: leave the camp cleaner than you found it.  

Keep it simple, stupid. Reduce complexity as much as possible.  

Follow standard conventions.  

Namespaces are a great idea.  

If the implementation is easy to explain, it may be a good idea.  

There should be one—and preferably only one—obvious way to do something.  

In the face of ambiguity, refuse the temptation to guess.  

Errors should never pass silently.  

Special cases are not special enough to break the rules.  

Readability counts.  

Sparse is better than dense.  

Flat is better than nested.  

Complex is better than complicated.  

Simple is better than complex.  

Explicit is better than implicit.  

Beautiful is better than ugly.  

Code must have unit tests before its merge is approved.  

Functions should do one thing well.  

It is necessary to avoid global variables.  

Write automated tests to verify code functionality and detect errors early.  

Design the programme for maintainability and extensibility by dividing complex problems into smaller, more manageable parts.  

Add comments to explain complex or logical parts of the code for others.  

Write clear, well-structured, and easy-to-understand code, using descriptive variable and function names.  

Organise code into small, single-purpose functions.  

Organise code into specialised modules.   

## ✨ Fundamentals ✨

* **KISS**: ➡️ **K**eep **I**t **S**imple, **S**tupid.
    * \* Focus on simplicity in.
    * design and implementation.
    * Avoid unnecessary complexity.

* ** **DRY**: 💧 **D**on't **R**epeat **Y**ourself.
    * Avoid duplication of code.
    * Each piece of knowledge must
    * have a single, unambiguous, unambiguous representation
    * and authoritative within a system.

* **YAGNI**: 🤔 **Y**ou **A**ren't **G**onna **N**eed **I**t.
    - \* Don't implement functionality that you believe
    - you might need in the
    - until you really need them.
    - need them.

* **POLA**: 💡 **P**rinciple **or**f **L**east **A**stonishment
    - \* The behaviour of a system
    - should be as intuitive
    - and predictable as possible for the
    - user or developer.

* **WORA**: 🌍 **W**rite **O**nce, **R**un **A**nywhere
	- \* A principle that seeks the
    - portability of the software between different
    - platforms without the need for modifications.


---

## 🧱 Object Oriented Design (SOLID) 🧱

* **SRP**: 🎯 **S**ingle **R**esponsibility **P**rinciple
  - A class must have one,
  - and only one, reason to change.

* ** **OCP**: 🔓🔒 **O**pen/**C**losed **P**rinciple
    - The software entities
    - entities (classes, modules, functions, etc.)
    - must be open for
    - extension, but closed for
    - modification.

* ** **LSP**: 🔄 **L**iskov **S**ubstitution **P**rinciple
    - \* Objects in a program
    - must be replaceable by instances
    - of their subtypes without altering
    - the correctness of that program.

* **ISP**: ✂️ **I**nterface **S**egregation **P**rinciple
    - \* No client shall be forced
    - to rely on interfaces that it does not use.
    - does not use.

* **DIP**: ⬆️⬇️ **D**ependency **I**nversion **P**rinciple
	- \* Abstractions should not be dependent on
    - on details.
    - Details must depend on
    - abstractions.




## ⚙️ Other Principles and Methodologies ⚙️

* **SoC**: 🧩 **S**eparation **or**f **C**oncerns
    - \* Separates the different responsibilities of
    - an application into distinct modules.

** **TDD**: 🧪➡️💻 **T**est-**D**riven **D**evelopment
    - \* Write the tests before
    - write code.

* **BDD**: 🗣️➡️💻 **B**ehavior-**D**riven **D**evelopment
    - Behaviour-driven development,
    - focusing on communication and
    - understanding of requirements.

* **MVP**: 👶 **M**inimum **V**iable **P**roduct
    - \* Version of a product with
    - the minimum characteristics necessary to be usable by the first
    - be usable by the first customers.
    - customers.

* **RAD**: ⚡ **R**apid **A**application **D**Development -
    - \* Development methodology which prioritises
    - rapid prototyping and user feedback.
    - and user feedback.

* **CI/CD**: 🔄📦 **C**ontinuous **I**ntegration / **C**ontinuous **D**elivery
	- \* Practice of integrating frequent
    - changes frequently into a shared repository and
    - shared repository and automate the
    - software delivery.

---

## 📐 Design Patterns (Key Acronyms) 📐

* **MVC**: 📊👁️‍🗨️🧠 **M**odel-**V**iew-**C**C**ontroller
    - \* Architecture pattern that separates
    - the representation of user information (View)
    - information representation (View), business
    - logic (Model) and user interaction (Controller).
    - user interaction (Controller).

* **MVVM**: 📊👁️‍🗨️🔗 **M**odel-**View**-**ViewModel**
    - Architectural pattern similar to
    - MVC, but introduces a
    - ViewModel to facilitate data
    - binding and testing in
    - user interfaces.




## 🛠️ Useful Technical Terms 🛠️

* **API**: 🔗 **A**application **P**rogramming **I**nterface
  - \* Set of rules and specifications
  - that allow different software components to communicate with each other.
  - software components to communicate with each other.

* **AOT**: ⏳➡️💻 **A**head-**O**f-**T**ime
    - \* Type of compilation where the
    - code is translated to machine
    - machine code before execution.

* **JIT**: 🏃➡️💻 **J**ust-**I**n-**T**ime
    - \* Type of compilation where the
    - code is compiled to machine
    - machine code during execution.

* **E2E**: 🌐➡️✅ **E**nd-**t**o-**E**nd
	- \* Type of test that verifies
    - the complete flow of an
    - application from the end-user's point of view.
    - end-user's point of view.

## Heuristics, sayings, wisdom.

* **Expression:**
 ### My 12 commandments. 👴

               🧘**Koan Zen of Marco**🧘
    - 1st Study the problem until you understand it.
    - 2th Analyse the problem to its primitives.
    - 3th Synthesise the problem to its conclusion.
    - 4th Describe the project to an ignorant friend.
    - 5th Describe the project to a wise friend.
    - 6th Describe the project to a paranoid.
    - 7th Reduce it to a list of steps.
    - 8th Simplify the steps.
    - 9th Atomise the steps.
    - 10th Translate the steps into instructions.
    - 11th Try that instruction and all the previous ones.
    - 12th You will abuse the code above all else.
    - 13th All you can hit is hardware, all you can curse is software.

    

### Common Sense 🦉

    - Group all the functions of the same topic in one module.
    - If you don't document and comment you are selfish.
    - Reduce, simplify, automate.
    - Name your functions thematically.
    - Name variables sub-thematically within the function.
    - If you need more than three nested ones, you're done.
    - If in your code you make something specific, make external into something abstract.
