def is_linear(coefficients):
    """
    Проверяет, что все элементы списка coefficients являются числовыми (int или float)
    Возвращает True, если список является «линейным»
    """
    return all(isinstance(c, (int, float)) for c in coefficients)


def round_value(val, accuracy):
    """
    Округляет число val до указанного количества десятичных знаков accuracy
    """
    return round(val, accuracy)


def simplex(obj, constraints, rhs, accuracy, is_maximization):
    """
    Реализация симплекс-метода

    Параметры:
    obj             – список коэффициентов целевой функции
    constraints     – список списков коэффициентов ограничений
    rhs             – список правых частей ограничений
    accuracy        – точность округления (количество знаков после запятой)
    is_maximization – булево значение: True для задачи максимизации, False для минимизации

    Возвращает:
    z_value  – оптимальное значение целевой функции.
    answers  – список оптимальных значений переменных x1, x2, ..., xn.
    """
    n = len(obj)  # число переменных в целевой функции
    m = len(constraints)  # число ограничений

    # Если задачи на минимизацию, меняем знак коэффициентов целевой функции
    if not is_maximization:
        obj = [-x for x in obj]

    # Формируем начальную симплекс-таблицу размером (m+1) × (n + m + 1)
    # +1 для столбца правых частей
    table = [[0 for _ in range(n + 1 + m)] for _ in range(m + 1)]  # Создаем таблицу

    # Заполняем первую строку (z-строку) коэффициентами -obj
    for i in range(n):
        table[0][i] = -obj[i]  # правая часть z (изначально 0)

    # Заполняем коэффициенты ограничений в строках 1..m
    for i in range(1, m + 1):
        for j in range(n):
            # Если в ограничении меньше коэффициентов, остальные останутся нулями
            if j < len(constraints[i - 1]):
                table[i][j] = constraints[i - 1][j]

    table[0][-1] = 0  # Правая часть для z
    for i in range(1, m + 1):  # Другие правые части
        table[i][-1] = rhs[i - 1]

    for i in range(1, m + 1):  # Заполняем переменные запаса
        for j in range(n, n + m):
            if j - n == i - 1:
                table[i][j] = 1

    # Инициализация списка базисных переменных: их номера – столбцы с единичной матрицей
    basis = [n + i for i in range(m)]  # [n, n+1, ..., n+m-1]

    z_value = 0  # текущее значение целевой функции

    # Основной цикл: пока в z-строке есть отрицательные коэффициенты (для задачи макс.)
    while any(round_value(x, accuracy) < 0 for x in table[0][:-1]):
        # Выбираем ключевой столбец: наиболее отрицательный коэффициент в z-строке
        key_col = -1
        min_val = float('inf')
        for i in range(n + m):
            if round_value(table[0][i], accuracy) < round_value(min_val, accuracy):
                min_val = table[0][i]
                key_col = i

        if key_col == -1:
            # Нет отрицательных коэффициентов – оптимум найден
            print("Не найден допустимый поворотный столбец. Метод не применим!")
            exit()

        # Тест минимального отношения для выбора ключевой строки
        key_row = -1
        min_ratio = float('inf')
        for i in range(1, m + 1):
            if round_value(table[i][key_col], accuracy) > 0:
                ratio = table[i][-1] / table[i][key_col]
                if 0 <= round_value(ratio, accuracy) < round_value(min_ratio, accuracy):
                    min_ratio = ratio
                    key_row = i

        if key_row == -1:
            # Если ни в одной строке не положительный коэффициент – решение неограничено
            print("Неограниченное решение. Метод не применим!")
            exit()

        # Нормируем ключевую строку (делим на опорный элемент)
        pivot = table[key_row][key_col]
        for i in range(n + m + 1):
            table[key_row][i] = round_value(table[key_row][i] / pivot, accuracy)

        # Обнуляем остальные элементы в ключевом столбце
        for i in range(m + 1):
            if i != key_row:
                divisor = table[i][key_col]
                for j in range(n + m + 1):
                    table[i][j] = round_value(table[i][j] - divisor * table[key_row][j], accuracy)

        # Обновляем базис: в key_row-1 позиции ставим номер новой базисной переменной
        basis[key_row - 1] = key_col

        # Проверяем вырожденность: значение RHS стало нулём
        if round_value(table[key_row][-1], accuracy) == 0:
            print(f"Обнаружена вырожденность в строке {key_row}. Базовая переменная равна нулю.")

        # Обновляем текущее значение целевой функции
        z_value = round_value(table[0][-1], accuracy)

    # После выхода из цикла составляем вектор ответов для x1..xn
    answers = [0] * n
    for i in range(m):
        if basis[i] < n:
            # Если базисная переменная – одна из исходных x1..xn, присваиваем её значение
            answers[basis[i]] = round_value(table[i + 1][-1], accuracy)

    return z_value, answers


def input_values():
    """
    Читает и валидирует входные данные из стандартного ввода:
    1) коэффициенты целевой функции
    2) число ограничений
    3) коэффициенты ограничений
    4) правые части ограничений
    5) требуемая точность округления
    6) тип задачи (макс./мин.)

    При неверном формате выбрасывает ValueError и завершает программу.
    """
    try:
        print("Введите коэффициенты целевой функции через пробел:")
        obj = list(map(float, input().split()))
        if not is_linear(obj):
            raise ValueError("Нелинейные коэффициенты в целевой функции.")
        n = len(obj)

        print("Введите количество ограничений:")
        m = int(input())
        constraints = []

        print("Введите коэффициенты функций ограничений через пробел (каждое ограничение на отдельной строке):")
        for i in range(m):
            constraint = list(map(float, input().split()))
            if len(constraint) > n:
                raise ValueError("Неверное количество коэффициентов в ограничениях.")
            if not is_linear(constraint):
                raise ValueError("Нелинейные коэффициенты в ограничениях.")
            constraints.append(constraint)

        print("Введите правые части ограничений через пробел:")
        rhs = list(map(float, input().split()))
        if len(rhs) != m:
            raise ValueError("Количество правых частей не совпадает с количеством ограничений.")

        print("Введите точность (количество знаков после запятой для округления):")
        accuracy = int(input())

        print("Вы хотите максимизировать функцию? (да/нет):")
        is_maximization = input().lower() == 'да'

    except ValueError:
        print("Метод не применим!")
        exit()

    return obj, constraints, rhs, accuracy, is_maximization


def output_values(z_value, answers, is_maximization):
    """
    Выводит сформулированную задачу и её решение:
    - тип оптимизации (макс./мин.)
    - целевая функция в символьном виде
    - ограничения
    - оптимальное значение z
    - значения переменных x1..xn
    """
    # Определяем строку «Максимизировать» или «Минимизировать»
    if is_maximization:
        optimization_type = "Максимизировать"
    else:
        optimization_type = "Минимизировать"

    # Формируем и выводим целевую функцию
    objective_terms = []
    for i, coeff in enumerate(obj):
        term = f"{coeff}*x{i + 1}"
        objective_terms.append(term)
    objective_str = " + ".join(objective_terms)

    print(f"{optimization_type} z = {objective_str}")

    # Выводим ограничения
    print("при ограничениях:")
    for i, constraint in enumerate(constraints):
        constraint_terms = []
        for j, coeff in enumerate(constraint):
            term = f"{coeff}*x{j + 1}"
            constraint_terms.append(term)
        constraint_str = " + ".join(constraint_terms)
        print(f"{constraint_str} <= {rhs[i]}")

    print()

    # Выводим оптимальное значение целевой функции
    if is_maximization:
        print("Максимальное z =", z_value)
    else:
        print("Минимальное z =", -z_value)

    # Выводим значения переменных-решения
    for i in range(len(answers)):
        print(f"x{i + 1} =", answers[i])


obj, constraints, rhs, accuracy, is_maximization = input_values()
z_value, answers = simplex(obj, constraints, rhs, accuracy, is_maximization)
output_values(z_value, answers, is_maximization)
