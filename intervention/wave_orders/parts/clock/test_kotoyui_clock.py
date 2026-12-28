"""kotoyui_clock の試験（架空の例だけ。この部品のファイルだけを import する）。"""
import kotoyui_clock as K


def test_near_times_are_alike_and_far_times_are_not():
    ps = K.primes(40)
    assert ps[:5] == [2, 3, 5, 7, 11]
    n1, n10, n100 = (K.clock_near(1, 1 + k, ps) for k in (1, 10, 100))
    assert K.clock_near(5, 5, ps) == 1.0 and n1 > n10 > n100 and n1 > 0.8 and abs(n100) < 0.1


def test_yesterday_and_today_are_read_apart():
    m = K.LineClock()
    t1, t2 = K.line_no(1, 1, 20), K.line_no(1, 2, 20)
    assert (t1, t2) == (1, 31)
    m.put("丙", "表", t1)
    m.put("丙", "裏", t2)
    assert m.read("丙", t1)[0][0] == "表" and m.read("丙", t2)[0][0] == "裏"


def test_old_report_is_not_erased_by_later_ones():
    m = K.LineClock()
    m.put("戊", "上", 1)
    for k in range(2, 301):
        m.put("物%d" % k, "所%d" % (k % 7), k)
    assert m.read("戊", 1)[0][0] == "上"


def test_segments_start_new_waves():
    m = K.LineClock(seg=50)
    m.put("丙", "表", 10)
    m.put("丙", "裏", 60)
    assert len(m.waves) == 2 and m.read("丙", 60)[0][0] == "裏" and m.read("丙", 200) == []
