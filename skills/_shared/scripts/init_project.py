#!/usr/bin/env python3
"""初始化国家社科基金申请项目的三份上下文文件。"""

from __future__ import annotations

import argparse
from pathlib import Path


FILES = ("task_plan.md", "findings.md", "progress.md")


def build_files(project_name: str, year: str, category: str, discipline: str) -> dict[str, str]:
    project_name = project_name.strip() or "待定课题"
    year = year.strip() or "待核验"
    category = category.strip() or "待定"
    discipline = discipline.strip() or "待定"

    task_plan = f"""# 申报计划：{project_name}

## 目标
完成符合 {year} 年国家社科基金年度项目要求的申请材料，并通过内容、合规、匿名和 Word 版式验收。

## 当前阶段
阶段 1：申报信息与官方规则确认

## 阶段

### 阶段 1：申报信息与官方规则确认
- [ ] 核对当年公告、申请书、论证活页和单位要求
- [ ] 核对项目类别、学科、资格、截止日期和匿名要求
- **状态：** 进行中

### 阶段 2：选题与论证框架
- [ ] 确认核心问题、研究视角和概念边界
- [ ] 完成选题说明和全文论证链
- **状态：** 待开始

### 阶段 3：分节写作与修改
- [ ] 完成课题设计论证各节
- [ ] 完成研究基础、成果和经费一致性检查
- **状态：** 待开始

### 阶段 4：评审与合规检查
- [ ] 完成模拟评审、事实核验、查重和匿名检查
- [ ] 处理申请人、同行和科研管理部门意见
- **状态：** 待开始

### 阶段 5：Word 交付
- [ ] 生成评阅版或清洁申报版
- [ ] 完成逐页渲染和最终验收
- **状态：** 待开始

## 已确认决策
- 申报年份：{year}
- 项目类别：{category}
- 学科：{discipline}

## 错误与阻塞
- 暂无。
"""

    findings = f"""# 申请项目事实源：{project_name}

## 项目概况
- 课题名称：待定
- 课题简称：{project_name}
- 申报年份：{year}
- 项目类别：{category}
- 学科：{discipline}
- 截止日期：待核验
- 当前材料：待补充

## 官方约束
- 当年公告与模板：待提供或核验
- 字数与格式：待核验
- 匿名要求：待核验
- 资格与重复申报：待核验

## 核心论证链
- 研究对象与边界：待明确
- 核心问题：待明确
- 学术史与争议：待梳理
- 未解决缺口：待明确
- 研究问题/目标：待明确
- 研究内容与方法：待设计
- 创新：待论证
- 预期成果：待明确
- 前期基础与可行性：待补充

## 当前大纲
- 待确认核心命题后建立。

## 证据与待核验事项
- 不在此复制文献全文；只记录关键证据、来源位置和核验状态。

## 已否决或过期结论
- 暂无。确认新方案后删除正文中的旧结论，只在此保留必要理由。
"""

    progress = f"""# 申报进展：{project_name}

## 当前状态
- 阶段：申报信息与官方规则确认
- 最近更新：未记录

## 重要进展与决定
- 已初始化三份上下文文件。

## 验证结果
- 尚未开始。

## 下一步
- 提供或核对 {year} 年官方公告、申请书和论证活页。
"""

    return {
        "task_plan.md": task_plan,
        "findings.md": findings,
        "progress.md": progress,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--path", type=Path, default=Path.cwd(), help="申请项目目录")
    parser.add_argument("--project-name", default="待定课题", help="课题简称")
    parser.add_argument("--year", default="待核验", help="申报年份")
    parser.add_argument("--category", default="待定", help="项目类别")
    parser.add_argument("--discipline", default="待定", help="申报学科")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    target = args.path.expanduser().resolve()
    existing = [name for name in FILES if (target / name).exists()]
    if existing:
        names = "、".join(existing)
        raise SystemExit(f"拒绝覆盖已有上下文文件：{names}")

    target.mkdir(parents=True, exist_ok=True)
    contents = build_files(args.project_name, args.year, args.category, args.discipline)
    for name in FILES:
        (target / name).write_text(contents[name], encoding="utf-8")

    print(f"已在 {target} 创建：{', '.join(FILES)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
