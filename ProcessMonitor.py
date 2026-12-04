import psutil
import os
import time

class Monitor():
    
    def __init__(self):
        pass
    
    def get_process_memory(self, process):
        return process.memory_full_info().uss / 1024**2


    def find_process_by_name(self, name):
        total_mem = 0.0

        current_pid = os.getpid()

        for process in psutil.process_iter(["name", "pid"]):
            try:
                if process.pid == current_pid:
                    continue

                if process.info["name"] and name.lower() in process.info["name"].lower():
                    memory = self.get_process_memory(process)
                    total_mem += memory

            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue

        return total_mem


    def find_cpu_usage(self, name):
        total_usage = 0

        for process in psutil.process_iter(["name"]):
            if process.info["name"] and name.lower() in process.info["name"].lower():
                try:
                    total_usage += process.cpu_percent(interval=None)
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue

        return total_usage
        
        
    def compare_processes(self, x, y):

        app1 = self.find_process_by_name(x) 
        app2 = self.find_process_by_name(y)
        print(f"{x}: {app1:.1f} MB")
        print(f"{y}: {app2:.1f} MB")
        if app1 > app2:
            try:
                percentage = ((app1 - app2) / app2) * 100
            except(ZeroDivisionError):
                print("An app doesn't exist")
                return
            print(f"{x} is using {percentage:.1f}% more RAM than {y} by {app1 - app2:.1f} MBS")

        elif app1 < app2:
            try:
                percentage = ((app2 - app1) / app2) * 100
            except(ZeroDivisionError):
                        print("An app doesn't exist")
                        return
            print(f"{x} is using {percentage:.1f}% less RAM than {y} by {app2 - app1:.1f} MBS")

        else:
            print(f"{x} and {y} are using the same amount of RAM")
        app1 = self.find_cpu_usage(x)
        app2 = self.find_cpu_usage(y)
        if app1 == 0 and app2 == 0:
            print(f"{x} and {y} both have low CPU usage (>1), they may be inactive")
        elif app1 == 0:
            print(f"{x} is using {app1}% of CPU Usage, this app may be inactive")
        elif app2 == 0:
            print(f"{y} is using {app2}% of CPU Usage, this app may be inactive")

    def get_processes(self):
        processes = []
        for process in psutil.process_iter(["name"]):
            processes.append((process.info['name']))
        
        
        return sorted(set(processes), key=lambda name: name.casefold())

