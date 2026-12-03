"""教学参考的确定性CPU测试；不导入或验证Megatron生产模块。"""

import math
import unittest

from engram_lab import (
    StreamingConv,
    causal_window,
    cross_entropy,
    finite_difference,
    fuse,
    hash_row,
    lookup_rows,
    matvec,
    rms_norm,
    scatter_add,
    sigmoid,
    signed_sqrt,
)


class EngramLabTests(unittest.TestCase):
    """以手算、独立离线卷积和中心差分交叉核对。"""

    def test_window_padding(self) -> None:
        self.assertEqual(causal_window([1, 2, 3], [0, 1, 2], 1, 3), [2, 1, 0])

    def test_window_document_boundary(self) -> None:
        self.assertEqual(causal_window([9, 8, 3, 4], [0, 1, 0, 1], 3, 3), [4, 3, 0])
        self.assertEqual(causal_window([7, 6, 3, 4], [0, 1, 0, 1], 3, 3), [4, 3, 0])

    def test_window_future_invariance(self) -> None:
        self.assertEqual(causal_window([1, 2, 3], [0, 1, 2], 1, 2), causal_window([1, 2, 9], [0, 1, 2], 1, 2))

    def test_window_invalid(self) -> None:
        for tokens, positions, index, order in [
            ([], [], 0, 2),
            ([1], [1], 0, 2),
            ([1, 2], [0, 3], 1, 2),
            ([1], [0], 0, 0),
        ]:
            with self.assertRaises(ValueError):
                causal_window(tokens, positions, index, order)

    def test_hash_hand_example(self) -> None:
        self.assertEqual(hash_row([2, 1], [3, 5], 7), 3)
        self.assertEqual(hash_row([2, 1], [3, 5], 11, 7), 10)

    def test_hash_range_and_collision(self) -> None:
        for token in range(100):
            self.assertTrue(7 <= hash_row([token], [3], 11, 7) < 18)
        self.assertEqual(hash_row([0], [1], 7), hash_row([7], [1], 7))

    def test_lookup_duplicate_and_copy(self) -> None:
        table = [[1.0, 2.0], [3.0, 4.0]]
        result = lookup_rows(table, [1, 0, 1])
        self.assertEqual(result, [[3, 4], [1, 2], [3, 4]])
        result[0][0] = 100
        self.assertEqual(table[1][0], 3)
        self.assertEqual(lookup_rows(table, []), [])

    def test_lookup_invalid(self) -> None:
        for table, rows in [([[1]], [-1]), ([[1]], [1]), ([[1], [1, 2]], [0]), ([], [])]:
            with self.assertRaises(ValueError):
                lookup_rows(table, rows)

    def test_scatter_duplicate(self) -> None:
        self.assertEqual(scatter_add(3, 2, [2, 0, 2], [[1, 2], [3, 4], [-0.5, 1]]), [[3, 4], [0, 0], [0.5, 3]])
        self.assertEqual(scatter_add(2, 1, [], []), [[0], [0]])

    def test_scatter_invalid(self) -> None:
        for rows, gradients in [([3], [[1, 2]]), ([0], [[1]]), ([0, 1], [[1, 2]])]:
            with self.assertRaises(ValueError):
                scatter_add(3, 2, rows, gradients)

    def test_matrix_and_rms(self) -> None:
        self.assertEqual(matvec([[1, 0], [0, 2], [1, -1]], [2, 3]), [2, 6, -1])
        self.assertAlmostEqual(sum(value**2 for value in rms_norm([3, 4], 0)), 2)
        self.assertEqual(rms_norm([0, 0]), [0, 0])
        with self.assertRaises(ValueError):
            rms_norm([0, 0], 0)
        with self.assertRaises(ValueError):
            matvec([[1, 2]], [1])

    def test_signed_sqrt_and_sigmoid_extremes(self) -> None:
        self.assertEqual([signed_sqrt(value) for value in [4, 0.25, 0, -4]], [2, 0.5, 0, -2])
        self.assertEqual(signed_sqrt(1e-10), 0.001)
        self.assertEqual(sigmoid(0), 0.5)
        self.assertEqual(sigmoid(-1000), 0)
        self.assertEqual(sigmoid(1000), 1)

    def test_forward_hand_example(self) -> None:
        result = fuse([1, 0, 0, 1], [1, 1], [[1, 0, 0, 0], [0, 1, 0, 0]], [[2, 0, 0, 0], [0, 0, 0, -1]], 0)
        self.assertAlmostEqual(result["score"], 1)
        self.assertAlmostEqual(result["gate"], 0.7310585786300049)
        self.assertAlmostEqual(result["output"][0], 2.46211715726001)
        self.assertAlmostEqual(cross_entropy(result["output"], 0), 0.10576613828965543, places=12)

    def test_same_memory_different_context(self) -> None:
        arguments = ([1, 0], [[1, 0], [0, 1]], [[1, 0], [0, 1]])
        first = fuse(arguments[0], [1, 1], arguments[1], arguments[2], 0)
        scaled = fuse(arguments[0], [2, 2], arguments[1], arguments[2], 0)
        negative = fuse(arguments[0], [-1, 1], arguments[1], arguments[2], 0)
        self.assertEqual(first["gate"], scaled["gate"])
        self.assertGreater(first["gate"], negative["gate"])
        self.assertEqual(first["value"], negative["value"])

    def test_ce_stability(self) -> None:
        self.assertAlmostEqual(cross_entropy([1000, 1000], 0), math.log(2))
        self.assertAlmostEqual(cross_entropy([1000, -1000], 1), 2000)
        with self.assertRaises(ValueError):
            cross_entropy([1], 1)

    def test_scalar_analytic_gradient(self) -> None:
        for parameter in [-2.0, 0.0, 2.0]:
            numeric = finite_difference(lambda value: cross_entropy([value, 0], 0), parameter)
            self.assertAlmostEqual(numeric, sigmoid(parameter) - 1, places=8)
        self.assertLess(cross_entropy([0.05, 0], 0), cross_entropy([0, 0], 0))

    def test_shared_row_gradient_by_difference(self) -> None:
        rows, targets, table = [0, 1, 0], [0, 1, 1], [0.3, -0.2]
        upstream = [[sigmoid(table[row]) - (1 if target == 0 else 0)] for row, target in zip(rows, targets)]
        analytic = scatter_add(2, 1, rows, upstream)
        for row in range(2):

            def objective(value: float) -> float:
                changed = table.copy()
                changed[row] = value
                return sum(cross_entropy([changed[selected], 0], target) for selected, target in zip(rows, targets))

            self.assertAlmostEqual(finite_difference(objective, table[row]), analytic[row][0], places=8)

    def test_gate_and_value_gradient_by_difference(self) -> None:
        key_matrix, value_matrix, hidden = [[1, 0], [0, 1]], [[2, 0], [0, -1]], [1, 1]
        memory = [1.0, 0.4]
        result = fuse(memory, hidden, key_matrix, value_matrix, 0)
        score, gate, value = result["score"], result["gate"], result["value"]
        probability = sigmoid(result["output"][0] - result["output"][1])
        upstream = [probability - 1, 1 - probability]
        radius = math.sqrt(sum(component**2 for component in memory) / 2)
        gate_sensitivity = sum(left * right for left, right in zip(upstream, value)) * gate * (1 - gate)
        score_sensitivity = gate_sensitivity / (2 * math.sqrt(abs(score)))
        for feature in range(2):
            key_derivative = [
                (1 if coordinate == feature else 0) / radius - memory[coordinate] * memory[feature] / (2 * radius**3)
                for coordinate in range(2)
            ]
            score_derivative = sum(key_derivative) / math.sqrt(2)
            value_derivative = [2 * gate * upstream[0], -gate * upstream[1]][feature]
            analytic = value_derivative + score_sensitivity * score_derivative

            def objective(component: float) -> float:
                changed = memory.copy()
                changed[feature] = component
                return cross_entropy(fuse(changed, hidden, key_matrix, value_matrix, 0)["output"], 0)

            self.assertAlmostEqual(finite_difference(objective, memory[feature]), analytic, places=7)

    def test_streaming_matches_independent_offline_convolution(self) -> None:
        values = [[1, 2], [2, -1], [3, 4], [-1, 2], [5, 1], [2, 1]]
        positions = [0, 1, 2, 0, 1, 2]
        weights = [[0.2, -0.1], [0.3, 0.4], [0.5, 0.6]]
        for dilation in [1, 2]:
            stream = StreamingConv(weights, dilation)
            for index, value in enumerate(values):
                expected = [0.0, 0.0]
                for tap, coefficients in enumerate(weights):
                    lag = (len(weights) - 1 - tap) * dilation
                    if lag <= positions[index]:
                        normalized = rms_norm(values[index - lag])
                        for feature in range(2):
                            expected[feature] += coefficients[feature] * normalized[feature]
                expected = [component * sigmoid(component) for component in expected]
                actual = stream.step(value, reset=positions[index] == 0)
                for left, right in zip(expected, actual):
                    self.assertAlmostEqual(left, right)
                self.assertLessEqual(len(stream.history), (len(weights) - 1) * dilation)

    def test_zero_current_gate_does_not_remove_history(self) -> None:
        convolution = StreamingConv([[1], [0]])
        convolution.step([1], reset=True)
        self.assertGreater(convolution.step([0])[0], 0)
        self.assertEqual(convolution.step([0], reset=True), [0])

    def test_zero_convolution_and_kernel_one(self) -> None:
        self.assertEqual(StreamingConv([[0, 0], [0, 0]]).step([2, -1]), [0, 0])
        convolution = StreamingConv([[1]])
        convolution.step([1])
        self.assertEqual(convolution.history, [])


if __name__ == "__main__":
    unittest.main()
