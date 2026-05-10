import pandas as pd
import matplotlib.pyplot as plt

# log dosyasını okuyo
try:
    df = pd.read_csv('satcom_logs.csv')
except FileNotFoundError:
    print("HATA: 'satcom_logs.csv' bulunamadı. Önce main.py'yi çalıştır!")
    exit()

# güvenlik analizi
status_counts = df['Status'].value_counts()

plt.figure(figsize=(10, 6))
colors = ['#4CAF50', '#F44336', '#FF9800'] # Yeşil, Kırmızı, Turuncu
plt.pie(status_counts, labels=status_counts.index, autopct='%1.1f%%', startangle=140, colors=colors)
plt.title('Security Analysis: Request Outcomes\n(ZTA & Blockchain Effectiveness)')
plt.axis('equal') 
plt.show()

# performans analizi
success_df = df[df['Status'] == 'SUCCESS']

if not success_df.empty:
    plt.figure(figsize=(10, 6))
    plt.bar(success_df['User_ID'], success_df['Latency(ms)'], color='#2196F3')
    plt.xlabel('User / Scenario')
    plt.ylabel('Latency (ms)')
    plt.title('System Performance: End-to-End Latency\n(Including Encryption + ZTA + Blockchain)')
    plt.grid(axis='y', linestyle='--', alpha=0.7)
    plt.show()
else:
    print("X.")