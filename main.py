import csv
import copy
import os
import threading

# --- 1. Sınıf Tanımları ---
class Process:
    def __init__(self, pid, arrival_time, burst_time, priority_str):
        self.pid = pid
        self.arrival_time = int(arrival_time)
        self.burst_time = int(burst_time)
        self.remaining_time = int(burst_time) # RR ve Preemptive için
        
        # Öncelik: High=1, Normal=2, Low=3 
        p_map = {"high": 1, "normal": 2, "low": 3}
        self.priority = p_map.get(priority_str.lower().strip(), 3)
        
        self.start_time = -1
        self.completion_time = 0
        self.waiting_time = 0
        self.turnaround_time = 0

    def __repr__(self):
        return f"Process({self.pid}, AT:{self.arrival_time}, BT:{self.burst_time}, PR:{self.priority})"

class Scheduler:
    def __init__(self):
        self.processes = []
        self.context_switch_time = 0.001  # PDF Madde 'e' için
        self.output_dir = "."  # Sonuç dosyalarının yazılacağı klasör

    def load_from_csv(self, filename):
        self.processes = []
        try:
            with open(filename, 'r', encoding='utf-8') as file:
                reader = csv.reader(file)
                next(reader) 
                for row in reader:
                    if len(row) < 4: continue
                    self.processes.append(Process(row[0], row[1], row[2], row[3]))
            print(f"Yüklenen süreç sayısı ({filename}): {len(self.processes)}")
        except Exception as e:
            print(f"Dosya okuma hatası ({filename}): {e}")

    # --- RAPORLAMA FONKSİYONU ---
    def write_output(self, algo_name, process_list, history):
        os.makedirs(self.output_dir, exist_ok=True)
        filename = os.path.join(self.output_dir, f"{algo_name}_Results.txt")
        with open(filename, "w", encoding="utf-8") as f:
            f.write(f"--- {algo_name} SONUÇLARI ---\n\n")
            
            # a) Zaman Tablosu
            f.write("a) Zaman Tablosu:\n")
            timeline = ""
            for item in history:
                # item formatı: (start, pid, end)
                timeline += f"[{item[0]}]--{item[1]}--[{item[2]}] "
            f.write(timeline + "\n\n")

            # Metrik Hesaplamaları
            total_wait = 0
            total_turnaround = 0
            max_wait = 0
            max_turnaround = 0
            
            for p in process_list:
                total_wait += p.waiting_time
                total_turnaround += p.turnaround_time
                if p.waiting_time > max_wait: max_wait = p.waiting_time
                if p.turnaround_time > max_turnaround: max_turnaround = p.turnaround_time

            avg_wait = total_wait / len(process_list) if process_list else 0
            avg_turnaround = total_turnaround / len(process_list) if process_list else 0

            # b) Bekleme Süreleri
            f.write(f"b) Bekleme Süresi -> Max: {max_wait}, Ortalama: {avg_wait:.2f}\n")
            
            # c) Tamamlanma Süreleri
            f.write(f"c) Tamamlanma Süresi -> Max: {max_turnaround}, Ortalama: {avg_turnaround:.2f}\n")

            # d) Throughput (İş Tamamlama) T=[50, 100, 150, 200]
            f.write("d) Throughput:\n")
            for t in [50, 100, 150, 200]:
                count = sum(1 for p in process_list if p.completion_time <= t)
                f.write(f"   T={t} için tamamlanan: {count}\n")

            # e) CPU Verimliliği
            total_duration = history[-1][2] if history else 0
            total_burst = sum(p.burst_time for p in process_list)
            if total_duration > 0:
                efficiency = (total_burst / total_duration) * 100
                f.write(f"e) Ortalama CPU Verimliliği: %{efficiency:.2f}\n")

            # f) Bağlam Değiştirme
            context_switches = len(history) 
            f.write(f"f) Toplam Bağlam Değiştirme (Parça sayısı): {context_switches}\n")
            
        print(f"Rapor oluşturuldu: {filename}")

    # --- ALGORİTMALAR ---

    # 1. FCFS
    def run_fcfs(self):
        procs = copy.deepcopy(self.processes)
        procs.sort(key=lambda x: x.arrival_time)
        
        current_time = 0
        history = []
        
        for p in procs:
            if current_time < p.arrival_time:
                history.append((current_time, "IDLE", p.arrival_time))
                current_time = p.arrival_time
            
            start = current_time
            current_time += p.burst_time
            end = current_time
            
            p.completion_time = end
            p.turnaround_time = p.completion_time - p.arrival_time
            p.waiting_time = p.turnaround_time - p.burst_time
            
            history.append((start, p.pid, end))
            
        self.write_output("FCFS", procs, history)

    # 2. Preemptive SJF (Shortest Remaining Time First)
    def run_sjf_preemptive(self):
        procs = copy.deepcopy(self.processes)
        current_time = 0
        completed = 0
        n = len(procs)
        history = []
        last_pid = None
        
        while completed < n:
            candidates = [p for p in procs if p.arrival_time <= current_time and p.remaining_time > 0]
            if not candidates:
                history.append((current_time, "IDLE", current_time + 1))
                current_time += 1
                last_pid = None
                continue
            
            current_proc = min(candidates, key=lambda x: (x.remaining_time, x.arrival_time))
            history.append((current_time, current_proc.pid, current_time + 1))
            
            current_proc.remaining_time -= 1
            current_time += 1
            
            if current_proc.remaining_time == 0:
                completed += 1
                current_proc.completion_time = current_time
                current_proc.turnaround_time = current_proc.completion_time - current_proc.arrival_time
                current_proc.waiting_time = current_proc.turnaround_time - current_proc.burst_time
        
        self.clean_and_write("SJF_Preemptive", procs, history)

    # 3. Non-Preemptive SJF
    def run_sjf_non_preemptive(self):
        procs = copy.deepcopy(self.processes)
        procs.sort(key=lambda x: x.arrival_time)
        completed = []
        history = []
        current_time = 0
        count = 0
        n = len(procs)
        
        while count < n:
            candidates = [p for p in procs if p.arrival_time <= current_time and p.completion_time == 0]
            if not candidates:
                next_arrival = min([p.arrival_time for p in procs if p.completion_time == 0])
                history.append((current_time, "IDLE", next_arrival))
                current_time = next_arrival
                continue
            
            shortest = min(candidates, key=lambda x: (x.burst_time, x.arrival_time))
            start = current_time
            current_time += shortest.burst_time
            end = current_time
            
            shortest.completion_time = end
            shortest.turnaround_time = shortest.completion_time - shortest.arrival_time
            shortest.waiting_time = shortest.turnaround_time - shortest.burst_time
            
            history.append((start, shortest.pid, end))
            completed.append(shortest)
            count += 1
            
        self.write_output("SJF_NonPreemptive", completed, history)

    # 4. Round Robin
    def run_round_robin(self, quantum=10):
        procs = copy.deepcopy(self.processes)
        procs.sort(key=lambda x: x.arrival_time)
        time = 0
        queue = []
        history = []
        completed_list = []
        
        i = 0
        n = len(procs)
        while i < n and procs[i].arrival_time <= time:
            queue.append(procs[i])
            i += 1
        if not queue and i < n:
             queue.append(procs[i])
             time = procs[i].arrival_time
             i += 1

        while queue:
            p = queue.pop(0)
            start = time
            exec_time = min(quantum, p.remaining_time)
            p.remaining_time -= exec_time
            time += exec_time
            end = time
            history.append((start, p.pid, end))
            
            while i < n and procs[i].arrival_time <= time:
                queue.append(procs[i])
                i += 1
            
            if p.remaining_time > 0:
                queue.append(p)
            else:
                p.completion_time = time
                p.turnaround_time = p.completion_time - p.arrival_time
                p.waiting_time = p.turnaround_time - p.burst_time
                completed_list.append(p)
            
            if not queue and i < n:
                history.append((time, "IDLE", procs[i].arrival_time))
                time = procs[i].arrival_time
                queue.append(procs[i])
                i += 1
                
        self.write_output("RoundRobin", completed_list, history)

    # 5. Preemptive Priority
    def run_priority_preemptive(self):
        procs = copy.deepcopy(self.processes)
        current_time = 0
        completed = 0
        n = len(procs)
        history = []
        
        while completed < n:
            candidates = [p for p in procs if p.arrival_time <= current_time and p.remaining_time > 0]
            if not candidates:
                history.append((current_time, "IDLE", current_time + 1))
                current_time += 1
                continue
            
            current_proc = min(candidates, key=lambda x: (x.priority, x.arrival_time))
            history.append((current_time, current_proc.pid, current_time + 1))
            
            current_proc.remaining_time -= 1
            current_time += 1
            
            if current_proc.remaining_time == 0:
                completed += 1
                current_proc.completion_time = current_time
                current_proc.turnaround_time = current_proc.completion_time - current_proc.arrival_time
                current_proc.waiting_time = current_proc.turnaround_time - current_proc.burst_time

        self.clean_and_write("Priority_Preemptive", procs, history)

    # 6. Non-Preemptive Priority
    def run_priority_non_preemptive(self):
        procs = copy.deepcopy(self.processes)
        current_time = 0
        count = 0
        n = len(procs)
        history = []
        
        while count < n:
            candidates = [p for p in procs if p.arrival_time <= current_time and p.completion_time == 0]
            if not candidates:
                next_arrival = min([p.arrival_time for p in procs if p.completion_time == 0])
                history.append((current_time, "IDLE", next_arrival))
                current_time = next_arrival
                continue
            
            highest_prio = min(candidates, key=lambda x: (x.priority, x.arrival_time))
            start = current_time
            current_time += highest_prio.burst_time
            end = current_time
            
            highest_prio.completion_time = end
            highest_prio.turnaround_time = end - highest_prio.arrival_time
            highest_prio.waiting_time = highest_prio.turnaround_time - highest_prio.burst_time
            
            history.append((start, highest_prio.pid, end))
            count += 1
            
        self.write_output("Priority_NonPreemptive", procs, history)

    # Yardımcı Fonksiyon (Preemptive history birleştirme)
    def clean_and_write(self, algo_name, procs, history):
        cleaned_history = []
        if history:
            current_start, current_pid, current_end = history[0]
            for i in range(1, len(history)):
                next_start, next_pid, next_end = history[i]
                if next_pid == current_pid and next_start == current_end:
                    current_end = next_end
                else:
                    cleaned_history.append((current_start, current_pid, current_end))
                    current_start, current_pid, current_end = next_start, next_pid, next_end
            cleaned_history.append((current_start, current_pid, current_end))
        self.write_output(algo_name, procs, cleaned_history)

    # BONUS: THREADING
    def run_all_threaded(self):
        print("\n--- BONUS: MULTI-THREADING MODU BAŞLATILIYOR ---\n")
        threads = [
            threading.Thread(target=self.run_fcfs),
            threading.Thread(target=self.run_sjf_non_preemptive),
            threading.Thread(target=self.run_sjf_preemptive),
            threading.Thread(target=self.run_round_robin),
            threading.Thread(target=self.run_priority_non_preemptive),
            threading.Thread(target=self.run_priority_preemptive)
        ]
        
        for t in threads: t.start()
        for t in threads: t.join()
        print("\n--- TÜM İŞLEMLER TAMAMLANDI ---\n")

# --- MAIN ---
if __name__ == "__main__":
    app = Scheduler()
    
    # Her durum kendi klasörüne yazılır; böylece sonuçlar birbirinin üzerine yazılmaz.
    cases = [
        ("CASE 1", "case1.csv", "Sonuclar_Case1"),
        ("CASE 2", "case2.csv", "Sonuclar_Case2"),
    ]
    for case_name, csv_file, output_dir in cases:
        print(f"\n>>> {case_name} ÇALIŞTIRILIYOR <<<\n")
        app.load_from_csv(csv_file)
        app.output_dir = output_dir
        app.run_all_threaded()
