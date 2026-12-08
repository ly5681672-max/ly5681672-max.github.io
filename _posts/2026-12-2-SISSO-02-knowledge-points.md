---
layout: post
title: "SISSO-02-knowledge-points"
date: 2026-12-02 16:13:00 +0800
---
1.|| ||这是什么意思？
$$
\|\boldsymbol{\beta}\|_0
=
\text{非零系数的数量}
$$

![2026-12-2-SISSO-02-knowledge-points.md-2026-12-02_16-26-36-2b8a0341](https://raw.githubusercontent.com/ly5681672-max/ly5681672-max.github.io/main/assets/img/learning-notes/2026-12-2-SISSO-02-knowledge-points.md-2026-12-02_16-26-36-2b8a0341.png)

![2026-12-2-SISSO-02-knowledge-points.md-2026-12-02_16-27-53-af647905](https://raw.githubusercontent.com/ly5681672-max/ly5681672-max.github.io/main/assets/img/learning-notes/2026-12-2-SISSO-02-knowledge-points.md-2026-12-02_16-27-53-af647905.png)

2.核心描述符识别方法
![2026-12-2-SISSO-02-knowledge-points.md-2026-12-02_16-38-34-4642120e](https://raw.githubusercontent.com/ly5681672-max/ly5681672-max.github.io/main/assets/img/learning-notes/2026-12-2-SISSO-02-knowledge-points.md-2026-12-02_16-38-34-4642120e.png)
![2026-12-2-SISSO-02-knowledge-points.md-2026-12-02_16-38-22-e3f683fb](https://raw.githubusercontent.com/ly5681672-max/ly5681672-max.github.io/main/assets/img/learning-notes/2026-12-2-SISSO-02-knowledge-points.md-2026-12-02_16-38-22-e3f683fb.png)
![2026-12-2-SISSO-02-knowledge-points.md-2026-12-02_16-37-04-757abb95](https://raw.githubusercontent.com/ly5681672-max/ly5681672-max.github.io/main/assets/img/learning-notes/2026-12-2-SISSO-02-knowledge-points.md-2026-12-02_16-37-04-757abb95.png)
![2026-12-2-SISSO-02-knowledge-points.md-2026-12-02_16-37-40-fb166255](https://raw.githubusercontent.com/ly5681672-max/ly5681672-max.github.io/main/assets/img/learning-notes/2026-12-2-SISSO-02-knowledge-points.md-2026-12-02_16-37-40-fb166255.png)

3.了解全称 Sure Independence Screening and Sparsifying Operator（确定性独立筛选与稀疏化算子）
Sparsifying	/ˈspɑːrsɪfaɪɪŋ/

4.程序之间的关系
![2026-12-2-SISSO-02-knowledge-points.md-2026-12-02_17-24-44-8e46ffda](https://raw.githubusercontent.com/ly5681672-max/ly5681672-max.github.io/main/assets/img/learning-notes/2026-12-2-SISSO-02-knowledge-points.md-2026-12-02_17-24-44-8e46ffda.png)

5.标准柯西分布
https://chatgpt.com/s/t_6b10cef1ef88819184feef4c581b9085
![2026-12-2-SISSO-02-knowledge-points.md-2026-12-03_10-08-26-66cbd50e](https://raw.githubusercontent.com/ly5681672-max/ly5681672-max.github.io/main/assets/img/learning-notes/2026-12-2-SISSO-02-knowledge-points.md-2026-12-03_10-08-26-66cbd50e.png)

6.分组边界按 sum(nsample(:itask-1)) + sum(ngroup(itask,:i-1)) + 1 计算?
我要找到当前分组的起始位置，就先数一数前面所有任务占了多少位置，再数一数当前任务前面几组占了多少位置，最后加 1

$$
\sum_{j=1}^{itask-1}nsample(j)
+
\sum_{k=1}^{i-1}ngroup(itask,k)+1
$$

7.rung 读作：/rʌŋ/ 特征经过数学运算扩展的层级，也就是特征生成的深度， PhiNN（ΦNN）当前程序所指的特征空间名称
![2026-12-2-SISSO-02-knowledge-points.md-2026-12-07_10-53-27-32c57911](https://raw.githubusercontent.com/ly5681672-max/ly5681672-max.github.io/main/assets/img/learning-notes/2026-12-2-SISSO-02-knowledge-points.md-2026-12-07_10-53-27-32c57911.png)

8.<intercept> 在 SISSO 中通常表示 截距项（Intercept），也就是回归模型中的常数项。
<maxae> 通常表示 Maximum Absolute Error（最大绝对误差）
![2026-12-2-SISSO-02-knowledge-points.md-2026-12-07_10-57-09-cdd30c76](https://raw.githubusercontent.com/ly5681672-max/ly5681672-max.github.io/main/assets/img/learning-notes/2026-12-2-SISSO-02-knowledge-points.md-2026-12-07_10-57-09-cdd30c76.png)
