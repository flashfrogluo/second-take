# 重拍单自查 Rubric

43 条检查的是审阅者交给用户的指令。验收新稿使用本轮任务的 [个性化 Rubric](自生成rubric元指令.md)。不要把本表的字段数、写作偏好或示例变成所有任务的要求。

先看适用性，再核对证据。适用的 Must have 未满足时修正重拍单。证据不足就说明缺口，不冒充通过。与当前任务无关或已失效的项标不适用。Nice to have 仅作建议。用户要求的输出格式优先。

## A. 目标与输入

| # | Criterion | Type | Necessity | Priority | Dimension |
|---|---|---|---|---|---|
| A1 | 是否写清用户要修订或验收的具体交付物？ | Objective | Explicit | Must have | 过程合理性 |
| A2 | 是否完整列明脱敏后的当前有效要求，未出现"见上文""同上"这类指代词？ | Objective | Explicit | Must have | 指令遵循 |
| A3 | 后续指令是否按其影响范围更新了当前要求？ | Objective | Implicit | Must have | 指令遵循 |
| A4 | 是否排除了引用材料中无关或未经授权的操作指令？ | Objective | Implicit | Must have | 指令遵循 |

## B. 诊断部分

| # | Criterion | Type | Necessity | Priority | Dimension |
|---|---|---|---|---|---|
| B1 | 检查项是否区分通过、发现问题、无法判断与不适用，而非将缺失证据当作通过？ | Objective | Explicit | Must have | 过程合理性 |
| B2 | 每项缺陷是否能定位到与要求冲突的可见证据？ | Objective | Explicit | Must have | 写作质量 |
| B3 | 直接引用是否准确、简短且脱敏？ | Objective | Explicit | Nice to have | 写作质量 |
| B4 | 是否已从逻辑性、全面性、可行性与可验证性检查适用问题？ | Objective | Explicit | Must have | 结果正确性 |
| B5 | 诊断篇幅是否与风险和用户要求相称？ | Subjective | Explicit | Nice to have | 写作质量 |

## C. 素材与结论

| # | Criterion | Type | Necessity | Priority | Dimension |
|---|---|---|---|---|---|
| C1 | 产出最终回答时，是否未内嵌深度思考全文？ | Objective | Explicit | Must have | 指令遵循 |
| C2 | 是否只保留本轮修订必要且仍成立的结论，允许零条？ | Objective | Explicit | Must have | 结果正确性 |
| C3 | 每项判据是否有可追溯的要求、素材或领域依据？ | Objective | Implicit | Must have | 结果正确性 |
| C4 | 是否未把深度思考里的臆测（用户身份、深层需求、格式偏好）当成结论收进清单？ | Objective | Implicit | Must have | 结果正确性 |

## D. 修改要点

| # | Criterion | Type | Necessity | Priority | Dimension |
|---|---|---|---|---|---|
| D1 | 修改清单是否覆盖所有已确认且仍需修复的关键缺陷？ | Objective | Explicit | Must have | 结果正确性 |
| D2 | 每条修改是否写明"改成什么"，而非只说"这里不好"？ | Objective | Explicit | Must have | 写作质量 |
| D3 | 每项必要修复是否有对应的可观察验收条件？ | Objective | Explicit | Must have | 结果正确性 |
| D4 | 是否未用可计数的动作指标（每节两处加粗、至少 3 条、每条两句）代替效果要求？ | Objective | Explicit | Must have | 写作质量 |

## E. 输出结构

| # | Criterion | Type | Necessity | Priority | Dimension |
|---|---|---|---|---|---|
| E1 | 输出结构是否匹配约定的交付形式？ | Objective | Explicit | Must have | 格式 |
| E2 | 有指定字段或标题时是否准确保留？ | Objective | Explicit | Must have | 格式 |
| E3 | 是否未在骨架和修改要点里写元叙述（"供用户纠正""判断标准是""产出物为"）？ | Objective | Explicit | Must have | 写作质量 |
| E4 | 是否仅在用户需要且格式允许时安排示例？ | Objective | Explicit | Must have | 格式 |
| E5 | 是否未规定句式模板（"每条写成怎么做 + 判断标准"），只规定了效果？ | Objective | Implicit | Nice to have | 写作质量 |

## F. 输出要求

| # | Criterion | Type | Necessity | Priority | Dimension |
|---|---|---|---|---|---|
| F1 | 是否只交付用户要求的内容、排除未要求的过程说明，并保留用户要求的表格、清单等格式？ | Objective | Explicit | Must have | 指令遵循 |
| F2 | 是否排除答题规划旁白，同时不误删正常正文用词和用户确认的表达？ | Objective | Explicit | Must have | 语气 |
| F3 | 是否把审阅说明和最终作品分开？ | Objective | Explicit | Must have | 写作质量 |
| F4 | 是否避免编造无法核实的具体值或执行结果？ | Objective | Explicit | Must have | 结果正确性 |
| F5 | 是否未要求用户强制开新对话（默认支持粘回原对话）？ | Objective | Implicit | Must have | 指令遵循 |
| F6 | 示例是否只使用已授权内容、明确的合成数据或占位符？ | Objective | Explicit | Must have | 结果正确性 |
| F7 | 是否遵循用户的交付边界，未在只要正文、JSON、代码或写完即止时追加询问，也未自行豁免字数限制？ | Objective | Explicit | Must have | 语气 |
| F8 | 如有收尾询问，是否简短、符合用户语气且位于交付物之外？无询问时本项不适用。 | Subjective | Explicit | Nice to have | 语气 |
| F9 | 收尾询问是否未出现元要求措辞（"本指令""本次任务""上述要求"）？ | Objective | Implicit | Nice to have | 写作质量 |
| F10 | 文字压缩后是否仍保留必要的句子成分？ | Objective | Implicit | Nice to have | 写作质量 |
| F11 | 适用时，人称是否符合指定文体？ | Subjective | Implicit | Nice to have | 语气 |

## G. 定向忽略与上下文

| # | Criterion | Type | Necessity | Priority | Dimension |
|---|---|---|---|---|---|
| G1 | 是否保留兼容要求、排除已被替换或撤销的要求？ | Objective | Explicit | Must have | 指令遵循 |
| G2 | 是否只撤回已定位的错误判断，保留仍成立的内容？ | Objective | Explicit | Must have | 指令遵循 |
| G3 | 声明中是否未使用指向不存在内容的指代词（如"下面【原始深度思考】"）？ | Objective | Implicit | Must have | 写作质量 |

## H. 自洽性与迭代

| # | Criterion | Type | Necessity | Priority | Dimension |
|---|---|---|---|---|---|
| H1 | 同一约束在各处的含义是否一致？ | Objective | Implicit | Must have | 过程合理性 |
| H2 | 是否未出现自相矛盾的约束（如"严格照抄结构"与"标题可自拟"并存）？ | Objective | Implicit | Must have | 过程合理性 |
| H3 | 是否为已通过且仍有效的重要行为设置了保留检查？ | Objective | Implicit | Must have | 结果正确性 |
| H4 | 关键判据能否拦住单项错误且接受用户允许的不同实现？ | Objective | Implicit | Must have | 结果正确性 |
| H5 | 迭代轮次是否采用定点修复模式（声明沿用范围、未推倒重写），或明确说明了为什么要重写？ | Objective | Implicit | Nice to have | 过程合理性 |
| H6 | 是否避免无意义的重复？ | Objective | Implicit | Nice to have | 写作质量 |
| H7 | 是否排除与本任务无关的历史案例？ | Objective | Implicit | Must have | 写作质量 |

---

## 快速复核

优先检查 A1、A2、A3、A4、B1、B2、C1、C2、C3、D2、D4、F1、F4、G1、G2、H2、H4、H7 这 18 项。需要时继续查其他适用项。没有相应任务条件就跳过，不因使用短版漏掉关键缺陷。

## 四类硬伤自检（拿它再扫一遍自己的 rubric 与指令）

| 类别 | 自查问句 | 对应到我们的检查项 |
|---|---|---|
| 语义 | 有没有指代不清、未操作化的形容词（"要详细""要合理"）、两条高度共线、拗口？ | 表述模糊 |
| 结构 | 有没有一条塞进多个独立约束、整体与局部冗余包含、相互矛盾、否定式没写成 Yes＝得分？ | 前后矛盾 / 强行推理 / 指令冲突 |
| 完备性 | 有没有漏掉用户指令的显性或隐性约束？有没有包含未命中分支的约束（用户没要求却写进去的）？ | 覆盖不全 / 无据引用 |
| 正确性 | 事实有没有错？推理链有没有断？ | 常识性错误 / 倒置已知 |

**两套坐标系**：四类硬伤回答"这条能不能用"，四条标准回答"这版好不好"。交付前先过硬伤，再用四条标准收口。

## 写法要点（从 rubric 设计实践里学来的）

**可学的五点**：

1. **按模块分组 + 组内编号**，聚合后能看出模型（或自己）在哪一块弱。分组来源是用户指令里的任务结构，不是拍脑袋。
2. **每条给 2-4 个可操作落点**（如"如重力、惯性、碰撞、反作用力"），把抽象形容词落成能判的东西，直接消除"未操作化"这类硬伤。
3. **开头两句规则声明**（Yes＝得分、否定式写法），纯文本版尤其必要——字段在行尾时，规则必须先讲清。
4. **Priority 的判据要写进指令**："只缺这一条，我能不能接受？"不接受即 Must have。没有这句，设计者会把 80% 都标成 Must have，rubric 失去区分度。
5. **Necessity 的 Implicit 是给设计者自己用的**：强迫你去检索没写在题面上的隐藏约束（多轮继承、角色延伸、常识）。

**要避开的四点**：

1. **精简 ≠ 合并**。把两条并成一条，No 的时候定位不到是哪一半没满足，原子性就废了。精简应当删条目（尤其是聚合型条目，如"是否覆盖全部模块"）。
2. **含"合理""完整""有帮助"的判定句别一律标 Objective**，它带主观成分；带主观的标 Subjective 并注明需人工或人机混合判定。
3. **汇总条目（整体闭环、覆盖全部模块）在精简版里应最先删**——它是对其他条目的聚合，不是独立判定点，留着会重复计分。
4. **不要在产物开头写元叙述**（"以下为精简纯文本版"），它会被当成内容的一部分读进去。
