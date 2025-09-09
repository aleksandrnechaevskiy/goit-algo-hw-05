import timeit
from collections import defaultdict
import os

# --- Функція для читання вмісту файлу ---
def read_file(filename):
    """Читає вміст файлу та повертає його як рядок."""
    if not os.path.exists(filename):
        print(f"Помилка: Файл '{filename}' не знайдено.")
        return None
    try:
        # Змінено кодування на 'cp1251'
        with open(filename, 'r', encoding='cp1251') as f:
            return f.read()
    except Exception as e:
        print(f"Помилка при читанні файлу '{filename}': {e}")
        return None

# --- Алгоритми пошуку ---

# 1. Алгоритм Кнута-Морріса-Пратта (KMP)
def compute_lps(pattern):
    lps = [0] * len(pattern)
    length = 0
    i = 1
    while i < len(pattern):
        if pattern[i] == pattern[length]:
            length += 1
            lps[i] = length
            i += 1
        else:
            if length != 0:
                length = lps[length - 1]
            else:
                lps[i] = 0
                i += 1
    return lps

def kmp_search(text, pattern):
    n = len(text)
    m = len(pattern)
    lps = compute_lps(pattern)
    i, j = 0, 0
    while i < n:
        if pattern[j] == text[i]:
            i += 1
            j += 1
        if j == m:
            return i - j
        elif i < n and pattern[j] != text[i]:
            if j != 0:
                j = lps[j - 1]
            else:
                i += 1
    return -1

# 2. Алгоритм Боєра-Мура (ВИПРАВЛЕНО)
def bad_char_heuristic(pattern):
    m = len(pattern)
    # Змінено на словник для підтримки Unicode
    bad_char = {}
    for i in range(m):
        bad_char[pattern[i]] = i
    return bad_char

def boyer_moore_search(text, pattern):
    n, m = len(text), len(pattern)
    bad_char = bad_char_heuristic(pattern)
    s = 0
    while s <= n - m:
        j = m - 1
        while j >= 0 and pattern[j] == text[s + j]:
            j -= 1
        if j < 0:
            return s
        else:
            # Використовуємо .get() для безпечного доступу до словника
            shift = j - bad_char.get(text[s + j], -1)
            s += max(1, shift)
    return -1

# 3. Алгоритм Рабіна-Карпа
def rabin_karp_search(text, pattern, q=101):
    n, m = len(text), len(pattern)
    d = 256
    p, t = 0, 0
    h = 1
    
    for i in range(m - 1):
        h = (h * d) % q
    
    for i in range(m):
        p = (d * p + ord(pattern[i])) % q
        t = (d * t + ord(text[i])) % q
    
    for i in range(n - m + 1):
        if p == t:
            if text[i : i + m] == pattern:
                return i
        if i < n - m:
            t = (d * (t - ord(text[i]) * h) + ord(text[i + m])) % q
            if t < 0:
                t = t + q
    return -1

# --- Функція для проведення тестування ---
def run_tests(text, test_cases, name):
    print(f"--- Тестування для {name} ---")
    results = defaultdict(dict)
    
    for search_text, text_type in test_cases:
        print(f"\nПідрядок: '{search_text}' ({text_type})")
        
        # Тест для KMP
        time_kmp = timeit.timeit(lambda: kmp_search(text, search_text), number=100)
        results[search_text]['KMP'] = time_kmp
        print(f"KMP: {time_kmp:.6f} сек")
        
        # Тест для Боєра-Мура
        time_bm = timeit.timeit(lambda: boyer_moore_search(text, search_text), number=100)
        results[search_text]['Boyer-Moore'] = time_bm
        print(f"Boyer-Moore: {time_bm:.6f} сек")
        
        # Тест для Рабіна-Карпа
        time_rk = timeit.timeit(lambda: rabin_karp_search(text, search_text), number=100)
        results[search_text]['Rabin-Karp'] = time_rk
        print(f"Rabin-Karp: {time_rk:.6f} сек")
        
    return results

# --- Основна частина програми ---
if __name__ == "__main__":
    text_st1 = read_file('стаття 1.txt')
    text_st2 = read_file('стаття 2.txt')
    
    if text_st1 is None or text_st2 is None:
        print("Не вдалося прочитати один або обидва файли. Робота програми зупинена.")
    else:
        test_cases_1 = [
            ("лінійний пошук", "існує"),
            ("вигаданий підрядок", "вигаданий")
        ]
        
        test_cases_2 = [
            ("рекомендаційної системи", "існує"),
            ("вигаданий підрядок", "вигаданий")
        ]
        
        results_1 = run_tests(text_st1, test_cases_1, "Стаття 1")
        print("\n" + "="*50 + "\n")
        results_2 = run_tests(text_st2, test_cases_2, "Стаття 2")
        
        print("\n\n=== ЗАГАЛЬНІ ВИСНОВКИ ===")
        
        print("\n--- Найшвидші алгоритми для Статті 1 ---")
        for pattern, times in results_1.items():
            fastest = min(times, key=times.get)
            print(f"Для підрядка '{pattern}': {fastest}")

        print("\n--- Найшвидші алгоритми для Статті 2 ---")
        for pattern, times in results_2.items():
            fastest = min(times, key=times.get)
            print(f"Для підрядка '{pattern}': {fastest}")