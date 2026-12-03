"""用标准库展示 Engram 的局部寻址、融合和共享行梯度；不是生产实现。"""

import math
from collections.abc import Callable, Sequence


def causal_window(tokens: Sequence[int], positions: Sequence[int], index: int, order: int, pad: int = 0) -> list[int]:
    """按从当前到过去的顺序返回窗口；位置0开始一个新文档。

    Args:
        tokens: 单个样本的非负 token ID 序列。
        positions: 与 tokens 等长，段内从0递增的位置序列。
        index: 当前序列索引。
        order: 窗口长度，必须大于0。
        pad: 越界位置的占位 ID。

    Returns:
        长度为 order 的 ID 列表。
    """
    if len(tokens) != len(positions) or not 0 <= index < len(tokens) or order < 1:
        raise ValueError("序列长度、索引或阶数不合法")
    if pad < 0 or any(token < 0 for token in tokens):
        raise ValueError("token ID 必须非负")
    for offset, position in enumerate(positions):
        if position < 0 or (offset == 0 and position != 0):
            raise ValueError("每个输入序列必须从位置0开始")
        if offset and position not in (0, positions[offset - 1] + 1):
            raise ValueError("段内位置必须递增1，或者重置为0")
    return [tokens[index - lag] if lag <= positions[index] and index - lag >= 0 else pad for lag in range(order)]


def hash_row(window: Sequence[int], multipliers: Sequence[int], modulus: int, offset: int = 0) -> int:
    """用整数乘法、异或和取模计算一个槽的全局行号。"""
    if not window or len(window) != len(multipliers) or modulus < 1 or offset < 0:
        raise ValueError("窗口、乘数、模数或偏移不合法")
    if any(value < 0 for value in window) or any(value < 0 for value in multipliers):
        raise ValueError("本教学实现只接受非负整数")
    mixed = 0
    for token, multiplier in zip(window, multipliers):
        mixed ^= token * multiplier
    return offset + mixed % modulus


def lookup_rows(table: Sequence[Sequence[float]], rows: Sequence[int]) -> list[list[float]]:
    """读取行的副本，拒绝 Python 默认允许的负索引。"""
    if not table or not table[0] or any(len(row) != len(table[0]) for row in table):
        raise ValueError("表必须为非空矩形")
    if any(row < 0 or row >= len(table) for row in rows):
        raise ValueError("行号越界")
    return [list(table[row]) for row in rows]


def scatter_add(
    row_count: int, width: int, rows: Sequence[int], upstream: Sequence[Sequence[float]]
) -> list[list[float]]:
    """把每次读取的上游梯度累加回对应表行。"""
    if row_count < 1 or width < 1 or len(rows) != len(upstream):
        raise ValueError("形状或梯度个数不合法")
    result = [[0.0] * width for _ in range(row_count)]
    for row, gradient in zip(rows, upstream):
        if not 0 <= row < row_count or len(gradient) != width:
            raise ValueError("行号或梯度宽度不合法")
        for feature, value in enumerate(gradient):
            result[row][feature] += value
    return result


def matvec(matrix: Sequence[Sequence[float]], vector: Sequence[float]) -> list[float]:
    """按输出行逐个求点积，不依赖数值库。"""
    if not vector or not matrix or any(len(row) != len(vector) for row in matrix):
        raise ValueError("矩阵和向量形状不匹配")
    return [sum(weight * value for weight, value in zip(row, vector)) for row in matrix]


def rms_norm(vector: Sequence[float], epsilon: float = 1e-6) -> list[float]:
    """计算 gamma 固定为1的 RMSNorm；epsilon=0仅供非零教学例。"""
    if not vector or epsilon < 0:
        raise ValueError("向量为空或 epsilon 为负")
    scale = math.sqrt(sum(value * value for value in vector) / len(vector) + epsilon)
    if scale == 0:
        raise ValueError("全零向量需要正 epsilon")
    return [value / scale for value in vector]


def sigmoid(value: float) -> float:
    """按正负分支计算 sigmoid，避免大负数引起指数溢出。"""
    if value >= 0:
        return 1.0 / (1.0 + math.exp(-value))
    exponential = math.exp(value)
    return exponential / (1.0 + exponential)


def signed_sqrt(value: float) -> float:
    """匹配当前仓库的绝对值下限与 sign 语义，不近似零点导数。"""
    if value == 0:
        return 0.0
    return math.copysign(math.sqrt(max(abs(value), 1e-6)), value)


def cross_entropy(logits: Sequence[float], target: int) -> float:
    """用减最大值的 log-sum-exp 计算单个目标的交叉熵。"""
    if not logits or not 0 <= target < len(logits):
        raise ValueError("logits或目标类别不合法")
    maximum = max(logits)
    normalizer = sum(math.exp(value - maximum) for value in logits)
    return math.log(normalizer) + (maximum - logits[target])


def fuse(
    memory: Sequence[float],
    hidden: Sequence[float],
    key_matrix: Sequence[Sequence[float]],
    value_matrix: Sequence[Sequence[float]],
    epsilon: float = 1e-6,
) -> dict[str, object]:
    """计算单位置的 key/query/value 与直接残差；卷积分支另算。"""
    if not hidden or len(key_matrix) != len(hidden) or len(value_matrix) != len(hidden):
        raise ValueError("投影输出宽度必须与 hidden 相等")
    key = rms_norm(matvec(key_matrix, memory), epsilon)
    query = rms_norm(hidden, epsilon)
    score = sum(left * right for left, right in zip(key, query)) / math.sqrt(len(hidden))
    gate = sigmoid(signed_sqrt(score))
    value = matvec(value_matrix, memory)
    gated = [gate * component for component in value]
    output = [state + increment for state, increment in zip(hidden, gated)]
    return {"key": key, "query": query, "score": score, "gate": gate, "value": value, "u": gated, "output": output}


class StreamingConv:
    """单样本因果逐通道卷积，权重顺序从最旧到当前。

    Args:
        weights: 形状 [kernel, hidden] 的无 bias 卷积权重。
        dilation: 相邻卷积抽头在时间上的间隔。
        epsilon: 卷积前 RMSNorm 的稳定常数。
    """

    def __init__(self, weights: Sequence[Sequence[float]], dilation: int = 1, epsilon: float = 1e-6) -> None:
        if not weights or not weights[0] or dilation < 1 or epsilon < 0:
            raise ValueError("卷积配置不合法")
        if any(len(row) != len(weights[0]) for row in weights):
            raise ValueError("卷积权重必须为矩形")
        self.weights = [list(row) for row in weights]
        self.dilation = dilation
        self.epsilon = epsilon
        self.history: list[list[float]] = []

    def step(self, gated_value: Sequence[float], reset: bool = False) -> list[float]:
        """输入当前u，返回 SiLU(conv(RMSNorm(u历史)))，reset隔离文档。"""
        if len(gated_value) != len(self.weights[0]):
            raise ValueError("当前向量宽度不匹配")
        if reset:
            self.history.clear()
        self.history.append(rms_norm(gated_value, self.epsilon))
        maximum_lag = (len(self.weights) - 1) * self.dilation
        result = [0.0] * len(gated_value)
        for tap, weights in enumerate(self.weights):
            lag = (len(self.weights) - 1 - tap) * self.dilation
            source = len(self.history) - 1 - lag
            if source >= 0:
                for feature, weight in enumerate(weights):
                    result[feature] += weight * self.history[source][feature]
        self.history = self.history[-maximum_lag:] if maximum_lag else []
        return [value * sigmoid(value) for value in result]


def finite_difference(function: Callable[[float], float], value: float, epsilon: float = 1e-5) -> float:
    """用中心差分近似平滑标量函数的导数。"""
    if epsilon <= 0:
        raise ValueError("差分步长必须为正")
    return (function(value + epsilon) - function(value - epsilon)) / (2.0 * epsilon)


def demo() -> None:
    """打印与教材完整手算例可对照的中间量及一次标量更新。"""
    rows = [hash_row([2, 1], [3, 5], 7), hash_row([2, 1], [3, 5], 11, 7)]
    table = [[0.0, 0.0] for _ in range(18)]
    table[3], table[10] = [1.0, 0.0], [0.0, 1.0]
    memory = [value for row in lookup_rows(table, rows) for value in row]
    result = fuse(memory, [1.0, 1.0], [[1, 0, 0, 0], [0, 1, 0, 0]], [[2, 0, 0, 0], [0, 0, 0, -1]], 0)
    print("rows:", rows)
    print("memory:", memory)
    for name, value in result.items():
        print(name + ":", value)
    print("toy loss:", cross_entropy(result["output"], 0))
    parameter = 0.0
    gradient = sigmoid(parameter) - 1.0
    updated = parameter - 0.1 * gradient
    print("scalar gradient:", gradient, "updated:", updated)
    print("loss before/after:", cross_entropy([parameter, 0], 0), cross_entropy([updated, 0], 0))


if __name__ == "__main__":
    demo()
