# 首条记录怎么写

下面是一幅虚构的黑白几何练习图的结构示例，不属于样本库。实际数据以校正朝向后的图像为准。下面的哈希占位符必须替换。若没有可信的测量或判断，保留待确认项，不要把示例当作观察结果。

## 来源与索引

将原图存到 `assets/originals/`。用常规文件校验工具获取完整 SHA-256，例如 PowerShell 中的 `Get-FileHash assets/originals/grid.png`。在 `samples/sources.json` 中保存来源数组。

```json
[{"source_id":"F0001","filename":"grid.png","sha256":"REPLACE_WITH_FILE_SHA256","size_px":[100,150],"original_paths":["grid.png"],"archive":"assets/originals/grid.png","works":["P0001"],"supplements":[]}]
```

`samples/index.json` 中的四角和外接框使用像素，右下角为开区间终点。多幅作品可以共享同一个图源编号。

```json
{"version":"0.1.1","next_id":"P0002","samples":[{"id":"P0001","source_id":"F0001","filename":"grid.png","label":"上下分区","region":"整幅","source_kind":"数字图像","visibility":"full","status":"valid","polygon_px":[[0,0],[100,0],[100,150],[0,150]],"box_px":[0,0,100,150],"base_units":"1","weight":"1"}]}
```

## 逐幅观察

`samples/analysis.jsonl` 每行一个 JSON 对象。每个推断的依据指向 evidence 内的编号。数值为示意，调色板的百分比总和约为 100。

```json
{"id":"P0001","filename":"grid.png","source_id":"F0001","status":"valid","label":"上下分区","region":"整幅","observations":["两个等高色块"],"inferences":{"context":"构成练习","concept_basis":["E1","E2","E3","E4"]},"unknowns":["创作意图"],"composition":"横线平分竖幅","typography":"无文字","color":{"assessment":"明度对比强","mean_value_pct":50,"mean_saturation_pct":0,"palette":[{"rgb":"#000000","pct":50},{"rgb":"#ffffff","pct":50}]},"imagery":"上黑下白","concept":"可能在表达对照","transferable_methods":["以水平分界组织两个主题"],"limitations":["不一定适合密集文案"],"evidence":[{"ref":"E1","detail":"全图仅见色块","confidence":"高"},{"ref":"E2","detail":"中线位于高度一半","confidence":"高"},{"ref":"E3","detail":"未见文字","confidence":"高"},{"ref":"E4","detail":"上下分别为黑白","confidence":"高"}],"confidence":{"visible":"高","inference":"低"},"geometry":{"visible_box_px":[100,150],"width_over_height":0.666667}}
```

## 同步清单

更新 `manifest.json` 时保留初始配置与主规范哈希。仅有上述一幅有效作品时，下列字段的值与索引一致。

```json
{"version":"0.1.1","batch":"L001","received_files":1,"unique_sources":1,"valid_count":1,"analysis_count":1,"coverage":1,"total_units":"1","default_weight":"1","unweighted_comparison":"1","next_id":"P0002","next_source_id":"F0002"}
```

把本次变更写入本地 CHANGELOG.md，再执行 `python scripts/audit.py`。完整的规则见 [增量采集](../workflows/incremental-learning.md)。
