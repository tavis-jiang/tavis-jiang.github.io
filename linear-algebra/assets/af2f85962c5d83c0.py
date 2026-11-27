"""导师用验证；它的通过不构成学生成绩。运行：python3 校验.py。"""
import importlib.util
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location('reference', Path(__file__).with_name('参考实现.py'))
r = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r)


def col(xs):
    return [[v] for v in xs]


class MathematicsChecks(unittest.TestCase):
    def test_worked_multiplication(self):
        self.assertEqual(r.matmul([[1, -1, 2], [0, 3, 1]], [[2, 0], [1, 4], [-1, 2]]), [[-1, 0], [2, 14]])
        self.assertEqual(r.matmul([[1, 2], [0, 1]], [[2, 0], [1, 3]]), [[4, 6], [1, 3]])

    def test_chapter2_computations(self):
        self.assertEqual(r.matmul([[2, 0, -1], [1, 3, 4]], col([1, 2, -1])), col([3, 3]))
        out = r.matmul([[1, 2], [2, 0], [-1, 1]], col([3, -2]))
        self.assertEqual([[v[0] + 1] for v in out], col([0, 7, -4]))
        self.assertEqual(r.matmul([[2, 1], [-1, 3], [0, 4]], col([2, -1])), col([3, -5, -4]))

    def test_chapter3_computations(self):
        a, b = [[2, 1], [-1, 3]], [[1, -2], [2, 0]]
        self.assertEqual(r.matmul(a, b), [[4, -4], [5, 2]])
        gf = r.matmul([[2, 0], [0, 3]], [[1, 1], [0, 1]])
        self.assertEqual(gf, [[2, 2], [0, 3]])
        self.assertEqual(r.matmul(gf, col([2, -1])), col([2, -3]))
        self.assertEqual(r.matmul([[0, 1], [0, 0]], [[0, 1], [0, 0]]), [[0, 0], [0, 0]])
        outer = r.matmul(col([2, -1]), [[3, 0, 4]])
        self.assertEqual(outer, [[6, 0, 8], [-3, 0, -4]])
        self.assertEqual(r.matmul(outer, col([1, 2, -1])), col([-2, 1]))

    def test_resources_and_sensor_chain(self):
        b = [[1, 3], [2, 1]]
        self.assertEqual(r.matmul([[4, 5]], b), [[14, 17]])
        self.assertEqual(r.matmul(r.matmul([[4, 5]], b), col([2, 3])), [[79]])
        sensor = [[1, 2], [2, 5]]
        display = [[2, 0], [1, -1]]
        self.assertEqual(r.matmul(sensor, col([2, 3])), col([8, 19]))
        self.assertEqual(r.matmul(display, sensor), [[2, 4], [-1, -3]])
        self.assertEqual(r.matmul(display, col([8, 19])), col([16, -11]))
        resource = [[1, 2], [2, 1], [1, 0]]
        self.assertEqual(r.matmul(resource, col([2, 3])), col([8, 7, 2]))
        self.assertEqual(r.matmul([[3, 2, 5]], resource), [[12, 8]])
        self.assertEqual(r.matmul([[12, 8]], col([2, 3])), [[48]])

    def test_inverse_examples(self):
        for a, expected in [([[1, 2], [3, 7]], [[7, -2], [-3, 1]]),
                            ([[2, 1], [1, 1]], [[1, -1], [-1, 2]]),
                            ([[0, 1], [1, 2]], [[-2, 1], [1, 0]])]:
            inv, trace = r.inverse(a)
            self.assertEqual(inv, expected)
            self.assertEqual(r.matmul(a, inv), r.identity(2))
            self.assertEqual(r.matmul(inv, a), r.identity(2))
            self.assertTrue(trace)

    def test_unique_and_infinite_solutions(self):
        self.assertEqual(r.solve([[2, 1], [1, 1]], [5, 3])['particular'], [2, 1])
        a, b = [[1, 2, 1], [2, 4, 3]], [4, 9]
        result = r.solve(a, b)
        self.assertEqual(result['status'], 'infinite')
        self.assertEqual(result['particular'], [3, 0, 1])
        self.assertEqual(result['directions'], [[-2, 1, 0]])
        self.assertEqual(r.matmul(a, col(result['particular'])), col(b))
        for direction in result['directions']:
            self.assertEqual(r.matmul(a, col(direction)), col([0, 0]))

    def test_inconsistent_and_zero_system(self):
        self.assertEqual(r.solve([[1, 1], [2, 2]], [2, 5])['status'], 'inconsistent')
        zero = r.solve([[0, 0]], [0])
        self.assertEqual(zero['status'], 'infinite')
        self.assertEqual(zero['directions'], [[1, 0], [0, 1]])
        self.assertEqual(r.solve([[0, 0]], [1])['status'], 'inconsistent')

    def test_parameter_cases(self):
        for a in [-2, 0, 2, 3]:
            for b in [0, 4, 6]:
                result = r.solve([[1, 1], [2, a]], [2, b])
                expected = 'unique' if a != 2 else ('infinite' if b == 4 else 'inconsistent')
                self.assertEqual(result['status'], expected)
                if a != 2:
                    y = F(b - 4, a - 2)
                    self.assertEqual(result['particular'], [2 - y, y])
        for a in [-3, 0, 2]:
            matrix = [[1, a], [2, 2*a]]
            self.assertEqual(r.matmul(matrix, col([-a, 1])), col([0, 0]))
            self.assertEqual(r.solve(matrix, [3, 6])['status'], 'infinite')
            self.assertEqual(r.solve(matrix, [3, 7])['status'], 'inconsistent')

    def test_sensitivity_exact_decimals(self):
        a = [[1, 1], [1, '1.001']]
        self.assertEqual(r.solve(a, [2, '2.001'])['particular'], [1, 1])
        self.assertEqual(r.solve(a, [2, '2.002'])['particular'], [0, 2])

    def test_rectangular_multiply_and_immutability(self):
        a, b = [[1, 2]], [[1, 0, 2], [0, 1, 3]]
        self.assertEqual(r.matmul(a, b), [[1, 2, 8]])
        self.assertEqual(a, [[1, 2]])
        self.assertEqual(b, [[1, 0, 2], [0, 1, 3]])
        self.assertEqual(r.matmul([[1]], [[2, 3]]), [[2, 3]])

    def test_invalid_inputs(self):
        invalid_calls = [(r.matmul, ([[1, 2]], [[1, 2]])),
                         (r.inverse, ([[1, 2, 3], [4, 5, 6]],)),
                         (r.inverse, ([[1, 2], [2, 4]],)),
                         (r.matrix, ([],)), (r.matrix, ([[]],)),
                         (r.matrix, ([[1], [2, 3]],)),
                         (r.solve, ([[1]], [1, 2])),
                         (r.rref, ([[1]], 2))]
        for function, args in invalid_calls:
            with self.subTest(function=function.__name__, args=args):
                with self.assertRaises(ValueError):
                    function(*args)

    def test_one_dimensional_and_row_swap(self):
        inv, _ = r.inverse([[2]])
        self.assertEqual(inv, [[F(1, 2)]])
        result = r.solve([[0, 1], [1, 2]], [2, 5])
        self.assertEqual(result['particular'], [1, 2])
        self.assertTrue(result['trace'][0].startswith('swap'))

    def test_counterexample_single_input_is_insufficient(self):
        a, b = [[1, 0], [0, 2]], [[1, 1], [0, 1]]
        ab, ba = r.matmul(a, b), r.matmul(b, a)
        self.assertNotEqual(ab, ba)
        self.assertEqual(r.matmul(ab, col([1, 0])), r.matmul(ba, col([1, 0])))

    def test_81_small_matrices_against_independent_formula(self):
        # Independent 2x2 determinant/adjugate oracle, not rref mirroring itself.
        for a, b, c, d in product([-1, 0, 1], repeat=4):
            mat = [[a, b], [c, d]]
            determinant = a*d - b*c
            if determinant == 0:
                with self.assertRaises(ValueError):
                    r.inverse(mat)
            else:
                expected = [[F(d, determinant), F(-b, determinant)],
                            [F(-c, determinant), F(a, determinant)]]
                inv, _ = r.inverse(mat)
                self.assertEqual(inv, expected)
                self.assertEqual(r.matmul(mat, inv), r.identity(2))


if __name__ == '__main__':
    unittest.main(verbosity=2)
