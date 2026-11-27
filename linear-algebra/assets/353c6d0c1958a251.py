"""导师参考实现。先完成手工追踪，再阅读；不记录为学习者自主代码。
使用标准库Fraction进行精确有理数运算。输入非空矩形数表；不支持0维矩阵。
"""
from fractions import Fraction


def matrix(rows):
    """复制、检查并转成有理数，不修改调用者的原矩阵。"""
    if not rows or not rows[0]:
        raise ValueError("本实现要求至少1行1列")
    width = len(rows[0])
    if any(len(row) != width for row in rows):
        raise ValueError("各行长度必须相同")
    return [[Fraction(v) for v in row] for row in rows]


def identity(n):
    if n < 1:
        raise ValueError("本实现要求正维数")
    return [[Fraction(i == j) for j in range(n)] for i in range(n)]


def transpose(rows):
    a = matrix(rows)
    return [list(col) for col in zip(*a)]


def matmul(left, right):
    """行乘列；不使用NumPy，不借助库乘法隐藏核心累加。"""
    a, b = matrix(left), matrix(right)
    m, n, p = len(a), len(a[0]), len(b[0])
    if n != len(b):
        raise ValueError("左列数必须等于右行数")
    result = [[Fraction(0) for _ in range(p)] for _ in range(m)]
    for i in range(m):
        for j in range(p):
            for k in range(n):
                result[i][j] += a[i][k] * b[k][j]
    return result


def rref(rows, coefficient_columns=None):
    """Gauss–Jordan。只在指定的系数列选主元，所有列同步操作。
    返回化简矩阵、主元列和操作日志；只对非零主元相除。
    """
    a = matrix(rows)
    m, width = len(a), len(a[0])
    n = width if coefficient_columns is None else coefficient_columns
    if not 1 <= n <= width:
        raise ValueError("系数列数超出允许范围")
    pivot_row, pivots, trace = 0, [], []
    for col in range(n):
        candidate = next((r for r in range(pivot_row, m) if a[r][col] != 0), None)
        if candidate is None:
            continue  # 这一列没有可用主元；绝不除以零。
        if candidate != pivot_row:
            a[pivot_row], a[candidate] = a[candidate], a[pivot_row]
            trace.append(f"swap R{pivot_row + 1}, R{candidate + 1}")
        pivot = a[pivot_row][col]
        a[pivot_row] = [v / pivot for v in a[pivot_row]]
        trace.append(f"R{pivot_row + 1} /= {pivot}")
        for row in range(m):
            if row == pivot_row:
                continue
            factor = a[row][col]
            if factor == 0:
                continue
            a[row] = [a[row][j] - factor * a[pivot_row][j] for j in range(width)]
            trace.append(f"R{row + 1} -= ({factor}) * R{pivot_row + 1}")
        pivots.append(col)
        pivot_row += 1
        if pivot_row == m:
            break
    return a, pivots, trace


def solve(left, right):
    """解Ax=b。b用一维列表输入；给出无解、唯一或参数族。
    directions中的向量乘自由参数后加particular，构成全部解。
    """
    a = matrix(left)
    m, n = len(a), len(a[0])
    if len(right) != m:
        raise ValueError("b长度必须等于方程数")
    aug = [a[i] + [Fraction(right[i])] for i in range(m)]
    reduced, pivots, trace = rref(aug, n)
    if any(all(row[j] == 0 for j in range(n)) and row[n] != 0 for row in reduced):
        return {"status": "inconsistent", "rref": reduced, "trace": trace}
    free = [j for j in range(n) if j not in pivots]
    particular = [Fraction(0) for _ in range(n)]
    for row, col in enumerate(pivots):
        particular[col] = reduced[row][n]
    directions = []
    for free_col in free:
        direction = [Fraction(0) for _ in range(n)]
        direction[free_col] = Fraction(1)
        for row, col in enumerate(pivots):
            direction[col] = -reduced[row][free_col]
        directions.append(direction)
    return {"status": "infinite" if free else "unique", "particular": particular,
            "directions": directions, "free_columns": free, "rref": reduced, "trace": trace}


def inverse(rows):
    a = matrix(rows)
    n = len(a)
    if len(a[0]) != n:
        raise ValueError("普通双侧逆在本实现中要求方阵")
    unit = identity(n)
    aug = [a[i] + unit[i] for i in range(n)]
    reduced, pivots, trace = rref(aug, n)
    if len(pivots) != n:
        raise ValueError("奇异矩阵不存在普通逆")
    result = [row[n:] for row in reduced]
    return result, trace


if __name__ == "__main__":
    a = [[2, 1], [1, 1]]
    inv, operations = inverse(a)
    print("导师演示：逆矩阵", inv)
    print("左向核验", matmul(a, inv))
    print("右向核验", matmul(inv, a))
    print("行操作", *operations, sep="\n")
