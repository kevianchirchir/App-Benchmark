import psutil
import os
import time

class Monitor():
    
    def __init__(self):
        pass
    
    def get_process_memory(process):
        return process.memory_full_info().uss / 1024**2


    def find_process_by_name(name):
        total_mem = 0.0

        current_pid = os.getpid()

        for process in psutil.process_iter(["name", "pid"]):
            try:
                if process.pid == current_pid:
                    continue

                if process.info["name"] and name.lower() in process.info["name"].lower():
                    memory = get_process_memory(process)
                    total_mem += memory

            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue

        return total_mem


    def find_cpu_usage(name):
        total_usage = 0

        for process in psutil.process_iter(["name"]):
            if process.info["name"] and name.lower() in process.info["name"].lower():
                try:
                    total_usage += process.cpu_percent(interval=None)
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue

        return total_usage
        
        
    def compare_processes(x, y):

        app1 = find_process_by_name(x + ".exe") + find_process_by_name("msedgewebview2.exe")
        app2 = find_process_by_name(y + ".exe")
        print(app1)
        print(app2)
        if app1 > app2:
            try:
                percentage = ((app1 - app2) / app2) * 100
            except(ZeroDivisionError):
                print("An app doesn't exist")
                return
            print(f"{x} is using {percentage:.1f}% more RAM than {y} at {app1 - app2:.1f} MBS")

        elif app1 < app2:
            try:
                percentage = ((app2 - app1) / app2) * 100
            except(ZeroDivisionError):
                        print("An app doesn't exist")
                        return
            print(f"{x} is using {percentage:.1f}% less RAM than {y} at {app2 - app1:.1f} MBS")

        else:
            print(f"{x} and {y} are using the same amount of RAM")


    def get_processes(self):
        processes = []
        for process in psutil.process_iter(["name", "pid"]):
            processes.append((process.info['name'], process.info['pid']))
        
        return processes

