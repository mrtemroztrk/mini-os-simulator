"""
Mini Operating System Simulator - Main Interface
----------------------------------------------
Interactive menu to demonstrate all OS simulator modules.

Usage: python main.py
"""

import sys
import os

# Add project root to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def demo_process_management():
    """Module 1: Process Management Demo"""
    print("\n" + "=" * 60)
    print("  MODULE 1 - Process Management")
    print("=" * 60)

    from process.process_manager import ProcessManager, InvalidStateTransition
    from process.pcb import NEW, READY, RUNNING, WAITING, TERMINATED

    pm = ProcessManager()

    # Create 3 processes
    p1 = pm.create_process(arrival_time=0, burst_time=5)
    p2 = pm.create_process(arrival_time=1, burst_time=3)
    p3 = pm.create_process(arrival_time=2, burst_time=8)

    # Full lifecycle simulation
    print("\n[SYSTEM] --- Simulating Process Lifecycle (PID: 1) ---")
    pm.admit(p1.pid)        # NEW -> READY
    pm.dispatch(p1.pid)     # READY -> RUNNING
    pm.block(p1.pid)        # RUNNING -> WAITING
    pm.wakeup(p1.pid)       # WAITING -> READY
    pm.dispatch(p1.pid)     # READY -> RUNNING
    pm.terminate(p1.pid)    # RUNNING -> TERMINATED

    # Invalid state transition simulation
    print("\n[SYSTEM] --- Simulating Invalid Transition (TERMINATED -> DISPATCH) ---")
    try:
        pm.dispatch(p1.pid)
    except InvalidStateTransition as e:
        print(f"[KERNEL TRAP] Caught invalid transition: {e}")

    # Process filtering by state
    pm.admit(p2.pid)
    pm.admit(p3.pid)
    print(f"\n[SYSTEM] Processes in READY state: {pm.list_by_state(READY)}")
    print(f"[SYSTEM] Processes in TERMINATED state: {pm.list_by_state(TERMINATED)}")


def demo_scheduling():
    """Module 2: CPU Scheduling"""
    print("\n" + "=" * 60)
    print("  MODULE 2 - CPU Scheduling")
    print("=" * 60)

    from process.pcb import PCB
    from scheduling.fcfs import fcfs_schedule
    from scheduling.round_robin import round_robin_schedule
    from scheduling.mlfq import MLFQ
    from scheduling.metrics import summarize, print_gantt_chart

    def make_processes():
        return [
            PCB(pid=1, arrival_time=0, burst_time=5),
            PCB(pid=2, arrival_time=1, burst_time=3),
            PCB(pid=3, arrival_time=2, burst_time=8),
            PCB(pid=4, arrival_time=3, burst_time=6),
        ]

    print("\n[SCHEDULER] --- First-Come, First-Served (FCFS) ---")
    procs = make_processes()
    log = fcfs_schedule(procs)
    print_gantt_chart(log)
    fcfs_metrics = summarize(procs, title="FCFS Metrics")

    print("\n[SCHEDULER] --- Round Robin (Quantum=3) ---")
    procs = make_processes()
    log = round_robin_schedule(procs, time_quantum=3)
    print_gantt_chart(log)
    rr_metrics = summarize(procs, title="Round Robin Metrics")

    print("\n[SCHEDULER] --- Multi-Level Feedback Queue (MLFQ) ---")
    print("            (Queues Q0=4, Q1=8, Q2=16)")
    procs = make_processes()
    mlfq = MLFQ(quantums=(4, 8, 16))
    log = mlfq.run(procs)
    gantt_log = [(pid, s, e) for pid, s, e, _ in log]
    print_gantt_chart(gantt_log)
    mlfq_metrics = summarize(procs, title="MLFQ Metrics")

    print("\n[SCHEDULER] === Algorithm Comparison ===")
    print(f"{'Algorithm':<20}{'Avg Waiting Time':<20}{'Avg Turnaround Time':<20}")
    print("-" * 60)
    print(f"{'FCFS':<20}{fcfs_metrics['avg_waiting']:<20.2f}{fcfs_metrics['avg_turnaround']:<20.2f}")
    print(f"{'Round Robin':<20}{rr_metrics['avg_waiting']:<20.2f}{rr_metrics['avg_turnaround']:<20.2f}")
    print(f"{'MLFQ':<20}{mlfq_metrics['avg_waiting']:<20.2f}{mlfq_metrics['avg_turnaround']:<20.2f}")


def demo_memory():
    """Module 3-6: Memory Management Demo"""
    print("\n" + "=" * 60)
    print("  MODULES 3 to 6 - Memory Management")
    print("=" * 60)

    print("\n[MMU] --- Module 3: Address Translation (Base+Limit) ---")
    from memory.address_translation import translate, SegmentationFault
    translate(50, base_register=1000, limit=200)
    translate(199, base_register=1000, limit=200)
    try:
        translate(250, base_register=1000, limit=200)
    except SegmentationFault as e:
        print(f"[KERNEL FAULT] Caught memory violation: {e}")

    print("\n[MMU] --- Module 4: Segmentation ---")
    from memory.segmentation import SegmentTable
    table = SegmentTable()
    table.add_segment("code", base=0, limit=500)
    table.add_segment("data", base=500, limit=300)
    table.add_segment("stack", base=800, limit=200)
    table.translate("code", 120)
    table.translate("data", 50)
    try:
        table.translate("stack", 250)
    except SegmentationFault:
        print("[KERNEL FAULT] Stack segment limit exceeded!")

    print("\n[MMU] --- Module 5: Paging ---")
    from memory.paging import PageTable, PageFault
    pt = PageTable(page_size=16)
    pt.map_page(0, 5)
    pt.map_page(1, 2)
    pt.map_page(2, 9)
    pt.translate(20)
    pt.translate(35)
    try:
        pt.translate(50)
    except PageFault:
        print("[KERNEL FAULT] Page fault! Page not present in main memory.")

    print("\n[MMU] --- Module 6: TLB (Translation Lookaside Buffer) ---")
    from memory.tlb import TLB, translate_with_tlb
    tlb = TLB(capacity=2)
    for va in [0, 20, 5, 35, 2]:
        translate_with_tlb(va, tlb, pt)
    print(f"\n[MMU] TLB Hit Ratio: {tlb.hit_ratio():.2%} "
          f"(hits={tlb.hit_count}, misses={tlb.miss_count})")


def demo_page_replacement():
    """Module 7: Page Replacement"""
    print("\n" + "=" * 60)
    print("  MODULE 7 - Page Replacement Algorithms")
    print("=" * 60)

    from replacement.fifo import run_reference_string as run_fifo
    from replacement.lru import run_reference_string as run_lru

    ref = [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]
    print(f"[VMM] Reference sequence: {ref}")
    print(f"[VMM] Available physical frames: 3\n")

    print("[VMM] --- FIFO Algorithm ---")
    fifo = run_fifo(ref, num_frames=3)
    for page, event, frames in fifo.history:
        print(f"  Access page {page:<3} -> {event:<5} | frames in RAM = {frames}")
    print(f"[VMM] FIFO total page faults: {fifo.page_faults}")

    print("\n[VMM] --- LRU Algorithm ---")
    lru = run_lru(ref, num_frames=3)
    for page, event, frames in lru.history:
        print(f"  Access page {page:<3} -> {event:<5} | frames in RAM = {frames}")
    print(f"[VMM] LRU total page faults: {lru.page_faults}")

    print("\n[VMM] --- Belady's Anomaly Demonstration (FIFO) ---")
    fifo_3 = run_fifo(ref, num_frames=3)
    fifo_4 = run_fifo(ref, num_frames=4)
    print(f"  FIFO with 3 frames -> {fifo_3.page_faults} page faults")
    print(f"  FIFO with 4 frames -> {fifo_4.page_faults} page faults")
    if fifo_4.page_faults > fifo_3.page_faults:
        print("  [ALERT] Belady's Anomaly detected: More memory resulted in more faults!")


def demo_concurrency():
    """Module 8-11: Concurrency Demo"""
    print("\n" + "=" * 60)
    print("  MODULES 8 to 11 - Concurrency & Synchronization")
    print("=" * 60)

    print("\n[CONCURRENCY] --- Module 8: Race Condition (Unsynchronized) ---")
    from concurrency.race_condition_demo import run_race_condition_demo
    run_race_condition_demo(num_threads=5, increments_per_thread=2000)

    print("\n[CONCURRENCY] --- Module 9: Mutex Locks (Synchronized) ---")
    from concurrency.mutex_demo import run_mutex_demo, run_bank_account_demo
    run_mutex_demo(num_threads=5, increments_per_thread=2000)
    run_bank_account_demo()

    print("\n[CONCURRENCY] --- Module 10: Semaphores (Producer-Consumer) ---")
    from concurrency.producer_consumer import run_producer_consumer_demo
    run_producer_consumer_demo(num_items=10, num_producers=2, num_consumers=2)

    print("\n[CONCURRENCY] --- Module 11: Concurrent Data Structures ---")
    from concurrency.threadsafe_queue import ThreadSafeQueue
    import threading
    q = ThreadSafeQueue()
    NUM = 10
    results = []
    results_lock = threading.Lock()

    def producer():
        for i in range(NUM):
            q.enqueue(f"payload-{i}")

    def consumer():
        for _ in range(NUM):
            item = q.dequeue()
            with results_lock:
                results.append(item)

    t1 = threading.Thread(target=producer)
    t2 = threading.Thread(target=consumer)
    t1.start(); t2.start()
    t1.join(); t2.join()
    print(f"  ThreadSafeQueue results: Expected {NUM}, Consumed {len(results)}, Left in queue {q.size()}")


def demo_disk():
    """Module 12-13: Disk Scheduling ve RAID"""
    print("\n" + "=" * 60)
    print("  MODULES 12 & 13 - Disk Scheduling & RAID")
    print("=" * 60)

    from disk.fcfs_disk import fcfs_disk_schedule
    from disk.sstf import sstf_disk_schedule

    requests = [98, 183, 37, 122, 14, 124, 65, 67]
    start = 53

    print(f"\n[DISK] Request Sequence: {requests}")
    print(f"[DISK] Initial Head Position: {start}")

    print("\n[DISK] --- Module 12: FCFS Scheduling ---")
    order, total = fcfs_disk_schedule(requests, start)
    print(f"  Head trajectory: {' -> '.join(map(str, order))}")
    print(f"  Total head movement: {total} tracks")

    print("\n[DISK] --- Module 12: SSTF Scheduling ---")
    order, total_sstf = sstf_disk_schedule(requests, start)
    print(f"  Head trajectory: {' -> '.join(map(str, order))}")
    print(f"  Total head movement: {total_sstf} tracks")
    print(f"  [METRIC] SSTF saved {total - total_sstf} tracks of movement vs FCFS.")

    print("\n[RAID] --- Module 13: RAID 0 (Data Striping) ---")
    from disk.raid import raid0_write, raid0_read_all, raid1_write, raid1_read
    data = ["Block-0", "Block-1", "Block-2", "Block-3", "Block-4", "Block-5"]
    disks = raid0_write(data, num_disks=3)
    for d in disks:
        print(f"  Array Disk {d.disk_id}: {d.blocks}")
    disks[1].fail()
    result = raid0_read_all(disks)
    print(f"  [ERROR] Disk 1 failed! Array readout: {result}")

    print("\n[RAID] --- Module 13: RAID 1 (Data Mirroring) ---")
    disks = raid1_write(data, num_disks=2)
    disks[0].fail()
    result = raid1_read(disks)
    print(f"  [RECOVERY] Disk 0 failed! Transparently reading from Disk 1: {result}")


def demo_filesystem():
    """Module 14-15: File System ve Journaling"""
    print("\n" + "=" * 60)
    print("  MODULES 14 & 15 - File System & Crash Recovery")
    print("=" * 60)

    from filesystem.fs_core import FileSystem, FileSystemError
    from filesystem.journaling import JournaledFileSystem

    fs = FileSystem()
    fs.create_directory("/home")
    fs.create_directory("/home/user")
    fs.create_file("/home/user/notes.txt", content="Hello World")
    fs.create_file("/home/user/todo.txt", content="Finish OS project")
    fs.create_directory("/home/user/projects")
    fs.create_file("/home/user/projects/main.py", content="print('Running OS')")

    print("\n[VFS] --- Module 14: File System Tree ---")
    fs.print_tree()

    print("\n[VFS] --- Module 14: Path Resolution (Lookup) ---")
    node = fs.lookup("/home/user/notes.txt")
    print(f"  Found: {node}, Content: '{node.content}'")

    print("\n[VFS] --- Module 14: File Deletion ---")
    fs.delete("/home/user/todo.txt")
    fs.print_tree()

    print("\n[VFS] --- Error Handling (Accessing deleted file) ---")
    try:
        fs.lookup("/home/user/todo.txt")
    except FileSystemError as e:
        print(f"  [EXCEPTION] {e}")

    print("\n[JOURNAL] --- Module 15: Crash Consistency (Write-Ahead Logging) ---")
    fs2 = FileSystem()
    fs2.create_directory("/data")
    jfs = JournaledFileSystem(fs2)

    print("[JOURNAL] Standard Operation:")
    jfs.create_file_journaled("/data/report.txt", content="Final Report")

    print("\n[JOURNAL] Simulating Power Failure during file creation:")
    jfs.create_file_journaled("/data/incomplete.txt", simulate_crash=True)

    print("\n[JOURNAL] Rebooting & Running Recovery Protocol:")
    jfs.recover()

    print("\n[VFS] File System state after recovery:")
    fs2.print_tree()


def demo_ssd_hdd():
    """Modul 16: SSD vs HDD Analysis"""
    print("\n" + "=" * 60)
    print("  MODULE 16 - SSD vs HDD Storage Analysis")
    print("=" * 60)

    import random
    from disk.ssd_hdd_analysis import print_comparison_report

    print("\n[STORAGE] --- Sequential Access Workload ---")
    requests = [98, 183, 37, 122, 14, 124, 65, 67]
    print_comparison_report(requests)

    print("\n\n[STORAGE] --- Random Access Workload (50 Blocks) ---")
    random.seed(42)
    random_requests = [random.randint(0, 200) for _ in range(50)]
    print_comparison_report(random_requests)


def demo_memory_visualizer():
    """Bonus: Memory Visualizer"""
    print("\n" + "=" * 60)
    print("  BONUS - Comprehensive Memory Visualizer")
    print("=" * 60)

    from memory.memmory_visualizer import run_memory_simulation
    access_sequence = [
        (1, 0), (1, 0),
        (1, 1), (2, 0), (1, 2),
        (2, 1), (1, 0),
    ]
    run_memory_simulation(access_sequence, num_frames=4, tlb_capacity=2)


# ── Menu Execution ────────────────────────────────────────────────────

DEMOS = [
    ("Module 1: Process Management", demo_process_management),
    ("Module 2: CPU Scheduling (FCFS, RR, MLFQ)", demo_scheduling),
    ("Module 3-6: Mem Management (BaseLimit, Seg, Page, TLB)", demo_memory),
    ("Module 7: Page Replacement (FIFO, LRU, Belady)", demo_page_replacement),
    ("Module 8-11: Concurrency (Locks, Semaphores, ThreadSafe)", demo_concurrency),
    ("Module 12-13: Disk Scheduling & RAID", demo_disk),
    ("Module 14-15: File System & Crash Consistency", demo_filesystem),
    ("Module 16: SSD vs HDD Analysis", demo_ssd_hdd),
    ("Bonus: Memory Visualizer", demo_memory_visualizer),
]


def main():
    while True:
        print("\n" + "=" * 60)
        print("  MINI OPERATING SYSTEM SIMULATOR")
        print("=" * 60)
        for i, (name, _) in enumerate(DEMOS, 1):
            print(f"  [{i}] {name}")
        print(f"  [{len(DEMOS) + 1}] Run All Modules")
        print(f"  [0] Exit Simulator")
        print()

        try:
            choice = input("Select an option: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nShutting down system...")
            break

        if choice == "0":
            print("Shutting down system...")
            break
        elif choice == str(len(DEMOS) + 1):
            for name, func in DEMOS:
                func()
        elif choice.isdigit() and 1 <= int(choice) <= len(DEMOS):
            _, func = DEMOS[int(choice) - 1]
            func()
        else:
            print("Invalid command. Please try again.")


if __name__ == "__main__":
    main()
