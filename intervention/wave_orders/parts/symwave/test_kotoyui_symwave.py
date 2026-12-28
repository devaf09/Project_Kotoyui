"""kotoyui_symwave の試験（架空の例だけ。この部品のファイルだけを import する）。"""
import numpy as np

import kotoyui_symwave as K


def test_same_name_same_wave_and_unit_size():
    a = K.sym("丙")
    assert a.dtype == np.complex64 and a.size == K.D
    assert np.array_equal(a, K.sym("丙")) and np.allclose(np.abs(a), 1.0, atol=1e-6)
    assert abs(K.near_wave(a, a) - 1.0) < 1e-5 and abs(K.near_wave(a, K.sym("丁"))) < 0.1


def test_bind_then_unbind_reads_the_pair_back():
    a, b = K.sym("丙"), K.sym("表")
    w = K.bind(a, b) + K.bind(K.sym("丁"), K.sym("裏"))
    got = K.unbind(w, a)
    assert K.near_wave(got, b) > 0.9 and abs(K.near_wave(got, K.sym("裏"))) < 0.1


def test_other_dimension():
    assert K.sym("丙", 64).size == 64
