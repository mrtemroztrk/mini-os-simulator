# Mini Operating System Simulator

A comprehensive, low-level Operating System Simulator built entirely in Python. This project models the fundamental hardware constraints and theoretical concepts of modern operating systems across 16 distinct modules, avoiding high-level abstractions in favor of deterministic, hardware-analogous data structures.

## 🚀 Features & Modules

This simulator successfully implements and mathematical validates the following OS concepts:

1. **Process Management:** PCB lifecycle state machines (NEW, READY, RUNNING, WAITING, TERMINATED) with strict Kernel-level transition security.
2. **CPU Scheduling:** Gantt chart generation and metrics analysis for FCFS, Round Robin, and MLFQ (Multi-Level Feedback Queue). Demonstrates the Convoy Effect and preemption trade-offs.
3. **Memory Management (Base+Limit):** Simulating hardware MMU traps (Segmentation Faults) for memory isolation.
4. **Memory Management (Paging):** Bitwise emulation of page tables and frames, triggering simulated Page Fault interrupts.
5. **Memory Management (TLB):** Emulating a hardware Translation Lookaside Buffer cache using `OrderedDict` to track Hit Ratios.
6. **Page Replacement Algorithms:** FIFO and LRU algorithms. Includes a mathematical proof of **Belady's Anomaly**.
7. **Concurrency & Race Conditions:** Bypassing the Python GIL to force thread collisions, demonstrating data corruption without synchronization.
8. **Synchronization (Mutex & Semaphores):** Solving Race Conditions using Locks and the Producer-Consumer problem using Semaphores.
9. **Disk Scheduling:** Comparing FCFS vs. SSTF (Shortest Seek Time First) to optimize mechanical head movement.
10. **RAID Architecture:** Simulating RAID 0 (Striping) speed and RAID 1 (Mirroring) hardware fault tolerance.
11. **Virtual File System (VFS):** Hierarchical tree structure for files and directories.
12. **Crash Consistency (Journaling):** Implementing Write-Ahead Logging (WAL). Features a simulated kernel panic and a successful rollback recovery protocol for incomplete disk writes.
13. **SSD vs HDD Analysis:** Mathematical latency modeling contrasting the mechanical seek time of HDDs against the fixed electronic latency of SSDs.

## 🛠️ Usage

The entire simulator is driven by a central, interactive terminal menu. 

1. Ensure you have Python 3.x installed.
2. Clone the repository.
3. Run the main entry point:

```bash
python main.py
```

From the interactive menu, you can execute individual modules, observe the authentic terminal traces, or run all demonstrations sequentially. 

## 📄 Documentation

The repository contains a highly detailed, comprehensive **15-page academic Technical Report** and an accompanying **Presentation** located in the `technical_document/` directory. These documents pair the authentic terminal execution logs directly with deep theoretical OS analyses.

## ⚙️ Testing

The underlying logic of all modules is heavily validated by a robust suite of 76 independent unit tests.

```bash
python -m unittest discover tests
```
