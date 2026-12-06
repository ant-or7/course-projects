# Robot Factory Manager

A desktop application built with **Java** and **Java Swing** to manage robot manufacturing slots, AI levels, production completion rates, and assigned engineering teams. Built as a 2nd-semester collaborative Object-Oriented Programming (OOP) course project.

<!-- Optional: Add a screenshot of the running GUI for your portfolio showcase -->
<!-- ![Robot Factory Manager Screenshot](images/screenshot.png) -->

## Features

- **Robot Management**
  - Create new robots in numbered factory slots (`0–99`) with a name, ID, AI level (`1–10`), price, and engineer team capacity.
  - Automatically categorizes AI levels from basic (`1–2`) to autonomous (`9–10`) in the live status view.
  - Update robot completion percentage (`%`) and remove robots from slots.
- **Engineer Assignment**
  - Assign engineers (Name, Department, Salary) to specific positions within a robot's team.
  - Remove assigned engineers from a robot slot.
- **Live Display & Persistent Storage**
  - Real-time scrollable display panel showing all active robots and their assigned engineers.
  - Automatic loading and saving of data via semicolon-delimited text files (`File/Robots.txt` and `File/Engineers.txt`).

## Tech Stack

- **Language:** Java
- **GUI Framework:** Java Swing & AWT (`JFrame`, `JLabel`, `JTextField`, `JButton`, `JTextArea`, `JScrollPane`)
- **Storage:** File I/O (`FileWriter`, `Scanner`)

## Project Structure

```text
Robot Factory Management/
├── Start.java                 # Application entry point
├── Entity/
│   ├── Robot.java             # Robot model, AI level descriptions, & engineer array
│   └── Engineer.java          # Engineer model (name, department, salary)
├── File/
│   ├── FileIO.java            # Read/write/update/remove operations for .txt storage
│   ├── Robots.txt             # Saved robot records
│   └── Engineers.txt          # Saved engineer records
├── GUI/
│   └── FactoryManager.java    # Main Swing window and event handling
└── images/
    ├── bg1.jpg                # Background image
    └── icon.jpg               # Window icon
```

## How to Run

1. **Clone the repository:**
   ```bash
   git clone https://github.com/<your-username>/<your-repo-name>.git
   cd "<your-repo-name>"
   ```

2. **Compile the Java source files:**
   ```bash
   javac Start.java Entity/*.java File/*.java GUI/*.java
   ```

3. **Run the application:**
   ```bash
   java Start
   ```

## Contributors

- Md. Atik Hasan Antor
- Quazi Mohammad Ehsan

## Course Context

Built during Semester 2 as part of our Object-Oriented Programming (Java) coursework to practice encapsulation, object relationships (`Robot` has-a `Engineer[]`), event-driven GUI programming, and file persistence.
