import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
import sys

print("Запуск скрипта...")
data_path = Path.cwd().parent / "result" / "out" / "_sensor_1.dat"

# 1. Проверка: существует ли файл
if not data_path.exists():
    print(f"ОШИБКА: Файл не найден по пути: {data_path}")
    print("Убедись, что ты запустил START.bat и PROC.bat!")
    sys.exit()

try:
    data = pd.read_csv(data_path, sep=r"\s+", encoding="utf-8-sig")
except Exception as e:
    print(f"ОШИБКА при чтении файла: {e}")
    sys.exit()

# 2. Проверка: есть ли нужные столбцы (d3...d11)
required_cols = ['TAU', 'd1', 'd2'] + [f'd{i}' for i in range(3, 12)]
missing = [c for c in required_cols if c not in data.columns]

if missing:
    print(f"ОШИБКА: В файле не хватает столбцов: {missing}")
    print(f"Доступные столбцы в файле: {list(data.columns)}")
    print("Скорее всего, kutdat не вывел все данные или PROC.bat не отработал.")
    sys.exit()

print("Данные успешно загружены. Строим графики...")

last_row = data.iloc[-1]
tau = data['TAU']
g_sim = data['d1']     
g_theor = data['d2']   

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 10))
plt.subplots_adjust(hspace=0.4)

# --- ГРАФИК 1: ДАВЛЕНИЕ ПО ДЛИНЕ ---
x = [0.15, 0.25, 0.35, 0.45, 0.55, 0.65, 0.75, 0.85, 0.95] 
p = [last_row[f'd{i}']/1e6 for i in range(3, 12)] 

ax1.plot(x, p, 'bo-', linewidth=2, markersize=8, label='Давление в ячейках')
ax1.axvline(x=0.5, color='red', linestyle='--', label='Дроссель (ξ=7)')
ax1.set_title('Распределение давления по длине трубы')
ax1.set_xlabel('Координата L, м')
ax1.set_ylabel('Давление P, МПа')
ax1.grid(True, alpha=0.3)
ax1.legend()
ax1.set_xlim(0, 1)

if p:
    ax1.set_ylim(min(p) - 0.01, max(p) + 0.01) 

# --- ГРАФИК 2: СРАВНЕНИЕ РАСХОДОВ ---
ax2.plot(tau, g_sim, color='tab:blue', linewidth=2, label='Расход по КОРСАР')
ax2.plot(tau, g_theor, color='tab:red', linestyle='--', linewidth=2, 
            label='Теория по Дарси (посчитано в КОРСАР)')

ax2.set_title('Сравнение расчетного и теоретического расхода')
ax2.set_xlabel('Время, с')
ax2.set_ylabel('Массовый расход G, кг/с')
ax2.grid(True, alpha=0.3)
ax2.legend()

if not g_sim.empty and not g_theor.empty:
    ax2.set_ylim(min(g_sim.min(), g_theor.min()) - 0.2, max(g_sim.max(), g_theor.max()) + 0.2)

output_path = data_path.resolve().parent / "pressure_and_flow_plot.png"
plt.savefig(output_path, dpi=180)
print(f"График успешно сохранен: {output_path}")
plt.show()