#!/usr/bin/env python3
'''校验《考点清单》CSV 是否符合六列 schema 与分档规则。

用法：
    python3 validate_blueprint.py 考点清单.csv
    python3 validate_blueprint.py 考点清单.csv --no-past-papers
    python3 validate_blueprint.py 考点清单.csv --max-a-ratio 0.25

退出码：0 = PASS，1 = FAIL（问题逐条打印到 stdout）。
'''

import argparse
import csv
import sys
from pathlib import Path

COLUMNS = ['章节', '考点', '可能考法', '权重', '档位', '依据']
METHODS = {'名词解释', '简答', '计算', '推导', '综合', '选择'}
GRADES = {'A', 'B', 'C'}


def load_rows(path: Path):
    for enc in ('utf-8-sig', 'utf-8', 'gbk'):
        try:
            with path.open(encoding=enc, newline='') as f:
                reader = csv.reader(f)
                rows = [r for r in reader if any(c.strip() for c in r)]
            return rows
        except UnicodeDecodeError:
            continue
    raise SystemExit('FAIL 无法识别文件编码：' + str(path))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('csv_path')
    ap.add_argument('--no-past-papers', action='store_true',
                    help='无往年真题：每条依据必须含「推断」')
    ap.add_argument('--max-a-ratio', type=float, default=0.30,
                    help='A 档占比上限，默认 0.30')
    args = ap.parse_args()

    path = Path(args.csv_path)
    if not path.exists():
        print('FAIL 文件不存在：' + str(path))
        return 1

    rows = load_rows(path)
    if not rows:
        print('FAIL 清单为空')
        return 1

    header = [c.strip() for c in rows[0]]
    problems = []

    if header != COLUMNS:
        problems.append('表头应为 ' + ','.join(COLUMNS) + '，实际为 ' + ','.join(header))

    data = rows[1:]
    if not data:
        problems.append('只有表头，没有考点行')

    seen = {}
    grade_counts = {'A': 0, 'B': 0, 'C': 0}
    valid_rows = 0

    for idx, row in enumerate(data, start=2):
        if len(row) < 6:
            problems.append('第' + str(idx) + '行：列数不足 6（实际 ' + str(len(row)) + '）')
            continue
        chapter, point, method, weight, grade, basis = [c.strip() for c in row[:6]]
        bad = []

        if not chapter:
            bad.append('章节为空')
        if not point:
            bad.append('考点为空')
        if method not in METHODS:
            bad.append('可能考法「' + method + '」不在枚举内')
        if grade not in GRADES:
            bad.append('档位「' + grade + '」只能是 A/B/C')
        if not basis:
            bad.append('依据为空')
        if args.no_past_papers and basis and '推断' not in basis:
            bad.append('无真题模式下依据必须标注「推断」')

        if weight:
            if weight.isdigit():
                if not 1 <= int(weight) <= 100:
                    bad.append('权重 ' + weight + ' 超出 1–100')
            elif '推断' not in weight:
                bad.append('权重「' + weight + '」既不是 1–100 整数，也未标「推断」')
        else:
            bad.append('权重为空')

        key = (chapter, point)
        if key in seen:
            bad.append('与第' + str(seen[key]) + '行重复')
        else:
            seen[key] = idx

        if grade in GRADES:
            grade_counts[grade] += 1
            valid_rows += 1
        if bad:
            problems.append('第' + str(idx) + '行：' + '; '.join(bad))

    total = valid_rows
    a_count = grade_counts['A']
    if total:
        a_ratio = a_count / total
        if a_ratio > args.max_a_ratio:
            problems.append('A 档 ' + str(a_count) + '/' + str(total) + ' = '
                            + str(round(a_ratio * 100)) + '%，超过上限 '
                            + str(round(args.max_a_ratio * 100)) + '%')
        if a_count == 0:
            problems.append('没有 A 档：无法确定主攻方向')

    if problems:
        print('FAIL ' + str(len(problems)) + ' 项问题')
        for p in problems:
            print('- ' + p)
        return 1

    print('PASS ' + str(total) + ' 个考点｜A ' + str(a_count)
          + ' (' + str(round(a_count / total * 100)) + '%)｜B '
          + str(grade_counts['B']) + '｜C ' + str(grade_counts['C']))
    return 0


if __name__ == '__main__':
    sys.exit(main())
