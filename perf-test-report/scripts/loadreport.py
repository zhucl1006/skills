#!/usr/bin/env python3
"""loadreport - 工具无关的压测报告生成器（v1.0）

将任意压测工具的原始产物转为统一的「标准指标 summary.json」与单档离线 HTML 报告。

支持来源 (--format)：
  locust-html   Locust 生成的 HTML 报告（读取内嵌 window.templateArgs）
  locust-csv    Locust --csv 前缀（<prefix>_stats.csv / _stats_history.csv / _failures.csv）
  k6-csv        k6 --out csv=<file>（逐笔原始样本）
  jmeter-jtl    JMeter JTL（CSV 格式，逐笔原始样本）
  generic-csv   通用逐笔 CSV：timestamp,name,elapsed_ms,success[,error][,users]

用法：
  # 1. 探测原始产物中的请求名称（方便确认 target_request）
  python3 loadreport.py --format locust-html --input run.html --list-requests

  # 2. 生成标准 HTML 报告与 summary.json
  python3 loadreport.py --format locust-html --input run.html --meta meta.yaml --out reports/<run_id>

依赖：仅使用 Python 3.10+ 标准库；meta 为 YAML 格式时需安装 PyYAML（或改用 JSON）。
退出码：0 = 通过 / 有条件通过 / 仅观察；2 = 未通过 / 实验无效。
"""
from __future__ import annotations

import argparse
import csv
import html
import json
import math
import re
import statistics
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

try:
    from zoneinfo import ZoneInfo
except ImportError:  # pragma: no cover
    ZoneInfo = None

SCHEMA_VERSION = "1.0"
BUCKET_S = 5
DEFAULT_MIN_STEADY = {
    "smoke": 0,
    "load": 300,
    "stress": 180,
    "soak": 1800,
    "spike": 0,
    "baseline": 300,
}
TEST_TYPE_LABEL = {
    "smoke": "冒烟 / 验活",
    "load": "负载测试",
    "stress": "压力探索",
    "soak": "稳定性（浸泡）",
    "spike": "尖峰 / 突波",
    "baseline": "基线比对",
}


# ----------------------------------------------------------------------------- helpers
def load_meta(path: str | None) -> dict:
    if not path:
        return {}
    text = Path(path).read_text(encoding="utf-8")
    if path.endswith((".yaml", ".yml")):
        try:
            import yaml  # type: ignore
        except ImportError:
            sys.exit("meta 为 YAML 需要 PyYAML：pip install pyyaml（或改用 JSON）")
        return yaml.safe_load(text) or {}
    return json.loads(text)


def parse_ts(v) -> float:
    """返回 epoch 秒。支持 epoch 秒/毫秒或 ISO 时间字符串。"""
    if isinstance(v, (int, float)):
        x = float(v)
    else:
        s = str(v).strip()
        if re.fullmatch(r"-?\d+(\.\d+)?", s):
            x = float(s)
        else:
            s = s.replace("Z", "+00:00")
            d = datetime.fromisoformat(s)
            if d.tzinfo is None:
                d = d.replace(tzinfo=timezone.utc)
            return d.timestamp()
    return x / 1000.0 if x > 1e11 else x


def pct(sorted_vals: list[float], p: float) -> float | None:
    if not sorted_vals:
        return None
    k = max(0, min(len(sorted_vals) - 1, math.ceil(p * len(sorted_vals)) - 1))
    return sorted_vals[k]


def fnum(v, default=None):
    try:
        if v is None or v == "" or v == "N/A":
            return default
        return float(v)
    except (TypeError, ValueError):
        return default


def classify_error(msg: str) -> str:
    m = msg or ""
    code = re.search(r"\b([1-5]\d\d)\b(?:\s|$|:|\s*Server|\s*Client)", m)
    low = m.lower()
    if "timeout" in low or "timed out" in low or "超时" in m or "逾時" in m:
        return "超时"
    if (
        "connection" in low
        or "refused" in low
        or "reset" in low
        or "remotedisconnected" in low
        or "连接" in m
        or "連線" in m
    ):
        return "连接错误"
    if code:
        c = int(code.group(1))
        if 400 <= c < 600:
            return f"HTTP {c}"
    if "graphql" in low or "errors" in low or "non-nullable" in low:
        return "GraphQL 错误"
    if "assert" in low or "business" in low or "业务" in m or "業務" in m:
        return "业务断言失败"
    return "其他"


# ----------------------------------------------------------------------------- adapters
# 每个 adapter 返回 dict：tool, start, end, host, rows[], timeseries[], errors[], series_scope
# rows: name, method, requests, failures, avg, min, max, p50, p90, p95, p99
# timeseries: t, users, rps, fail_s, p50, p95 (+ target_rps, target_p95 若可得)

def adapt_locust_html(path: str, target: str | None) -> dict:
    s = Path(path).read_text(encoding="utf-8")
    m = re.search(r"window\.templateArgs\s*=\s*", s)
    if not m:
        sys.exit("找不到 window.templateArgs，这不是有效的 Locust HTML 报告。")
    obj, _ = json.JSONDecoder().raw_decode(s[m.end():])
    rows = []
    for r in obj.get("requests_statistics", []):
        if r.get("name") == "Aggregated":
            continue
        rows.append(
            dict(
                name=r["name"],
                method=r.get("method", ""),
                requests=int(r["num_requests"]),
                failures=int(r["num_failures"]),
                avg=r.get("avg_response_time"),
                min=r.get("min_response_time"),
                max=r.get("max_response_time"),
                p50=r.get("median_response_time"),
                p90=None,
                p95=r.get("response_time_percentile_0.95"),
                p99=r.get("response_time_percentile_0.99"),
            )
        )
    for rt in obj.get("response_time_statistics", []):
        for row in rows:
            if row["name"] == rt.get("name") and row["method"] == rt.get("method"):
                row["p90"] = rt.get("0.9")
    ts = []
    for h in obj.get("history", []):
        def val(k):
            v = h.get(k)
            return v[1] if isinstance(v, list) else v

        ts.append(
            dict(
                t=parse_ts(h["time"]),
                users=val("user_count"),
                rps=val("current_rps"),
                fail_s=val("current_fail_per_sec"),
                p50=val("response_time_percentile_0.5"),
                p95=val("response_time_percentile_0.95"),
            )
        )
    errors = [
        dict(name=f["name"], message=f["error"], count=int(f["occurrences"]))
        for f in obj.get("failures_statistics", [])
    ]
    return dict(
        tool="Locust",
        start=parse_ts(obj["start_time"]),
        end=parse_ts(obj["end_time"]),
        host=obj.get("host"),
        rows=rows,
        timeseries=ts,
        errors=errors,
        series_scope="aggregated",
    )


def adapt_locust_csv(prefix: str, target: str | None) -> dict:
    p = Path(prefix)
    stats = Path(f"{prefix}_stats.csv")
    if not stats.exists():
        sys.exit(f"找不到 {stats}")
    rows = []
    with stats.open(encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["Name"] == "Aggregated":
                continue
            rows.append(
                dict(
                    name=r["Name"],
                    method=r.get("Type", ""),
                    requests=int(r["Request Count"]),
                    failures=int(r["Failure Count"]),
                    avg=fnum(r["Average Response Time"]),
                    min=fnum(r["Min Response Time"]),
                    max=fnum(r["Max Response Time"]),
                    p50=fnum(r.get("50%")),
                    p90=fnum(r.get("90%")),
                    p95=fnum(r.get("95%")),
                    p99=fnum(r.get("99%")),
                )
            )
    ts, tgt = [], {}
    hist = Path(f"{prefix}_stats_history.csv")
    if hist.exists():
        with hist.open(encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                t = parse_ts(r["Timestamp"])
                if r["Name"] == "Aggregated":
                    ts.append(
                        dict(
                            t=t,
                            users=fnum(r["User Count"], 0),
                            rps=fnum(r["Requests/s"], 0),
                            fail_s=fnum(r["Failures/s"], 0),
                            p50=fnum(r.get("50%")),
                            p95=fnum(r.get("95%")),
                        )
                    )
                elif target and r["Name"] == target:  # 仅 --csv-full-history 包含单请求时序
                    tgt[t] = (fnum(r["Requests/s"], 0) - fnum(r["Failures/s"], 0), fnum(r.get("95%")))
    scope = "aggregated"
    if tgt:
        scope = "aggregated+target"
        for row in ts:
            if row["t"] in tgt:
                row["target_rps"], row["target_p95"] = tgt[row["t"]]
    errors = []
    fail = Path(f"{prefix}_failures.csv")
    if fail.exists():
        with fail.open(encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                errors.append(dict(name=r["Name"], message=r["Error"], count=int(r["Occurrences"])))
    start = ts[0]["t"] - BUCKET_S if ts else None
    end = ts[-1]["t"] if ts else None
    return dict(
        tool="Locust",
        start=start,
        end=end,
        host=None,
        rows=rows,
        timeseries=ts,
        errors=errors,
        series_scope=scope,
        _prefix=str(p),
    )


def from_samples(
    samples: list[dict],
    users_points: list[tuple[float, float]],
    tool: str,
    target: str | None,
    host=None,
) -> dict:
    """samples: t(sec), name, elapsed(ms), ok(bool), error(str)."""
    if not samples:
        sys.exit("没有任何请求样本。")
    samples.sort(key=lambda x: x["t"])
    start, end = samples[0]["t"], samples[-1]["t"]
    by_name = defaultdict(list)
    for s in samples:
        by_name[s["name"]].append(s)
    rows = []
    for name, ss in by_name.items():
        ok = sorted(x["elapsed"] for x in ss if x["ok"])
        bad = [x for x in ss if not x["ok"]]
        # 成功请求一行（延迟口径：成功请求），失败请求另起一行，与 Locust 统计习惯一致
        if ok:
            rows.append(
                dict(
                    name=name,
                    method="OK",
                    requests=len(ok),
                    failures=0,
                    avg=statistics.fmean(ok),
                    min=ok[0],
                    max=ok[-1],
                    p50=pct(ok, 0.5),
                    p90=pct(ok, 0.9),
                    p95=pct(ok, 0.95),
                    p99=pct(ok, 0.99),
                )
            )
        if bad:
            bl = sorted(x["elapsed"] for x in bad)
            rows.append(
                dict(
                    name=name,
                    method="FAIL",
                    requests=len(bad),
                    failures=len(bad),
                    avg=statistics.fmean(bl),
                    min=bl[0],
                    max=bl[-1],
                    p50=pct(bl, 0.5),
                    p90=pct(bl, 0.9),
                    p95=pct(bl, 0.95),
                    p99=pct(bl, 0.99),
                )
            )
    # 时序分桶
    buckets = defaultdict(list)
    for s in samples:
        buckets[int((s["t"] - start) // BUCKET_S)].append(s)
    up = sorted(users_points)
    ts = []
    nb = int((end - start) // BUCKET_S) + 1
    for b in range(nb):
        t = start + (b + 1) * BUCKET_S
        ss = buckets.get(b, [])
        lat = sorted(x["elapsed"] for x in ss)
        tg = [x for x in ss if x["name"] == target]
        tg_ok = sorted(x["elapsed"] for x in tg if x["ok"])
        users = None
        if up:
            cand = [u for (ut, u) in up if ut <= t]
            users = cand[-1] if cand else up[0][1]
        ts.append(
            dict(
                t=t,
                users=users,
                rps=len(ss) / BUCKET_S,
                fail_s=sum(1 for x in ss if not x["ok"]) / BUCKET_S,
                p50=pct(lat, 0.5),
                p95=pct(lat, 0.95),
                target_rps=len(tg_ok) / BUCKET_S,
                target_p95=pct(tg_ok, 0.95),
            )
        )
    errs = defaultdict(int)
    for s in samples:
        if not s["ok"]:
            errs[(s["name"], s.get("error") or "未知错误")] += 1
    errors = [dict(name=k[0], message=k[1], count=v) for k, v in errs.items()]
    return dict(
        tool=tool,
        start=start,
        end=end + 0.001,
        host=host,
        rows=rows,
        timeseries=ts,
        errors=errors,
        series_scope="aggregated+target",
    )


def adapt_k6_csv(path: str, target: str | None) -> dict:
    samples, users = [], []
    with open(path, encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            mn = r.get("metric_name")
            if mn == "vus":
                users.append((parse_ts(r["timestamp"]), fnum(r["metric_value"], 0)))
            elif mn == "http_req_duration":
                status = r.get("status") or ""
                exp = (r.get("expected_response") or "").lower()
                ok = exp == "true" if exp in ("true", "false") else status[:1] in ("2", "3")
                err = r.get("error") or (f"HTTP {status}" if status else "")
                samples.append(
                    dict(
                        t=parse_ts(r["timestamp"]),
                        name=r.get("name") or r.get("url") or "?",
                        elapsed=fnum(r["metric_value"], 0),
                        ok=ok,
                        error=None if ok else (err or f"HTTP {status}"),
                    )
                )
    return from_samples(samples, users, "k6", target)


def adapt_jmeter_jtl(path: str, target: str | None) -> dict:
    samples, users = [], []
    with open(path, encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            t = parse_ts(r["timeStamp"])
            ok = str(r.get("success", "")).lower() == "true"
            code = r.get("responseCode", "")
            msg = r.get("failureMessage") or r.get("responseMessage") or ""
            samples.append(
                dict(
                    t=t,
                    name=r["label"],
                    elapsed=fnum(r["elapsed"], 0),
                    ok=ok,
                    error=None
                    if ok
                    else (f"HTTP {code} {msg}".strip() if code.isdigit() else (msg or code or "失败")),
                )
            )
            if r.get("allThreads"):
                users.append((t, fnum(r["allThreads"], 0)))
    return from_samples(samples, users, "JMeter", target)


def adapt_generic_csv(path: str, target: str | None) -> dict:
    samples, users = [], []
    with open(path, encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            t = parse_ts(r["timestamp"])
            ok = str(r["success"]).strip().lower() in ("1", "true", "yes", "ok")
            samples.append(
                dict(
                    t=t,
                    name=r["name"],
                    elapsed=fnum(r["elapsed_ms"], 0),
                    ok=ok,
                    error=None if ok else (r.get("error") or "失败"),
                )
            )
            if r.get("users"):
                users.append((t, fnum(r["users"], 0)))
    return from_samples(samples, users, "通用 CSV", target)


ADAPTERS = {
    "locust-html": adapt_locust_html,
    "locust-csv": adapt_locust_csv,
    "k6-csv": adapt_k6_csv,
    "jmeter-jtl": adapt_jmeter_jtl,
    "generic-csv": adapt_generic_csv,
}


# ----------------------------------------------------------------------------- analysis
def merge_by_name(rows: list[dict]) -> dict[str, dict]:
    """同名多行合并：计数加总；延迟取「非全失败行」中请求数最多者（成功请求口径）。"""
    out = {}
    for name in dict.fromkeys(r["name"] for r in rows):
        rs = [r for r in rows if r["name"] == name]
        req = sum(r["requests"] for r in rs)
        fail = sum(r["failures"] for r in rs)
        ok_rows = [r for r in rs if r["failures"] < r["requests"]]
        lat = max(ok_rows, key=lambda r: r["requests"]) if ok_rows else None
        mixed = bool(lat and lat["failures"] > 0)
        out[name] = dict(
            name=name,
            requests=req,
            failures=fail,
            success=req - fail,
            fail_rate=(fail / req * 100) if req else 0.0,
            avg=lat and lat["avg"],
            p50=lat and lat["p50"],
            p90=lat and lat["p90"],
            p95=lat and lat["p95"],
            p99=lat and lat["p99"],
            max=lat and lat["max"],
            latency_scope="含失败请求" if mixed else "仅成功请求",
            split_rows=len(rs),
        )
    return out


def analyze(run: dict, meta: dict) -> dict:
    test = meta.get("test", {})
    load = meta.get("load", {})
    ttype = test.get("type", "load")
    target = test.get("target_request")
    required = test.get("required_requests", []) or []
    warmup = float(load.get("warmup_s", 30))
    planned = load.get("users")
    min_steady = float(load.get("min_steady_s", DEFAULT_MIN_STEADY.get(ttype, 300)))
    thr = meta.get("thresholds", {}) or {}

    merged = merge_by_name(run["rows"])
    duration = (run["end"] - run["start"]) if run.get("start") and run.get("end") else None
    ts = run["timeseries"]

    # 负载实况
    peak = max((x["users"] or 0) for x in ts) if ts and any(x["users"] is not None for x in ts) else None
    ramp_end = None
    if ts and peak:
        goal = min(peak, planned) if planned else peak
        for x in ts:
            if (x["users"] or 0) >= goal * 0.99:
                ramp_end = x["t"]
                break
    steady_start = (ramp_end + warmup) if ramp_end else None
    steady_s = max(0.0, run["end"] - steady_start) if steady_start and run.get("end") else None
    ramp_s = (ramp_end - run["start"]) if ramp_end and run.get("start") else None
    st = [x for x in ts if steady_start and x["t"] >= steady_start]

    def mean(key, rows):
        v = [x[key] for x in rows if x.get(key) is not None]
        return statistics.fmean(v) if v else None

    def med(key, rows):
        v = [x[key] for x in rows if x.get(key) is not None]
        return statistics.median(v) if v else None

    t = merged.get(target) if target else None
    kpi = {}
    if t:
        kpi = dict(
            target=target,
            requests=t["requests"],
            success=t["success"],
            failures=t["failures"],
            fail_rate_pct=t["fail_rate"],
            success_rps_overall=(t["success"] / duration) if duration else None,
            p50_ms=t["p50"],
            p90_ms=t["p90"],
            p95_ms=t["p95"],
            p99_ms=t["p99"],
            max_ms=t["max"],
            avg_ms=t["avg"],
            latency_scope=t["latency_scope"],
        )
    total_req = sum(r["requests"] for r in merged.values())
    total_fail = sum(r["failures"] for r in merged.values())
    steady = dict(
        window_start=steady_start,
        window_s=steady_s,
        total_rps=mean("rps", st),
        total_p95_ms=med("p95", st),
        total_fail_s=mean("fail_s", st),
        target_success_rps=mean("target_rps", st) if run["series_scope"].endswith("target") else None,
        target_p95_ms=med("target_p95", st) if run["series_scope"].endswith("target") else None,
    )

    # ---------------- 有效性检核
    V = []

    def chk(name, status, detail):
        V.append(dict(item=name, status=status, detail=detail))

    if not target:
        chk("目标请求已指定", "FAIL", "meta.test.target_request 未填写，无法判定目标业务请求。")
    elif not t:
        chk("目标请求存在", "FAIL", f"原始产物中找不到「{target}」，不得以 Aggregated 替代。")
    else:
        chk("目标请求存在", "PASS", f"{target}：{t['requests']:,} 次")
        chk("目标请求有成功样本", "PASS" if t["success"] > 0 else "FAIL", f"成功 {t['success']:,} 次")
    for rq in required:
        r = merged.get(rq)
        if not r:
            chk(f"必要步骤：{rq}", "FAIL", "未发生，前置链路可能未执行。")
        elif r["failures"]:
            chk(f"必要步骤：{rq}", "WARN", f"{r['requests']:,} 次，失败 {r['failures']}（{r['fail_rate']:.2f}%）")
        else:
            chk(f"必要步骤：{rq}", "PASS", f"{r['requests']:,} 次，0 失败")
    if planned and peak is not None:
        st_ = "PASS" if peak >= planned * 0.99 else ("WARN" if peak >= planned * 0.9 else "FAIL")
        chk("达到计划用户数", st_, f"峰值 {peak:g} / 计划 {planned}")
    elif peak is None:
        chk("达到计划用户数", "WARN", "产物没有用户数时序，无法确认实际负载。")
    if ttype != "smoke":
        if steady_s is None:
            chk("有效采样时长", "WARN", "无法计算稳态区间。")
        else:
            chk(
                "有效采样时长",
                "PASS" if steady_s >= min_steady else "WARN",
                f"稳态 {fmt_dur(steady_s)}（升压 {fmt_dur(ramp_s)} + 预热 {warmup:g}s 后）；要求 ≥ {fmt_dur(min_steady)}",
            )
    chk("时序数据完整", "PASS" if len(ts) >= 3 else "WARN", f"{len(ts)} 个时间点")
    chk(
        "延迟口径已注明",
        "PASS" if test.get("latency_source") else "WARN",
        test.get("latency_source") or "未说明耗时来源（客户端墙钟 / 服务端字段）。",
    )
    if ttype != "smoke":
        obs = meta.get("server_observation")
        chk(
            "服务端观测",
            "PASS" if obs and obs.get("summary") else "WARN",
            (obs or {}).get("summary") or "未提供同时间窗 CPU / 内存 / 重启 / 错误日志，结论仅限客户端观察。",
        )
        lg = meta.get("load_generator")
        chk(
            "压测机健康",
            "PASS" if lg and lg.get("summary") else "WARN",
            (lg or {}).get("summary") or "未提供压测机 CPU / 网络状态，无法排除压测端瓶颈。",
        )

    # ---------------- 门槛评估
    E = []
    if t:
        def ev(label, actual, limit, op, unit):
            if limit is None:
                return
            ok = actual is not None and (actual <= limit if op == "<=" else actual >= limit)
            E.append(
                dict(
                    metric=label,
                    actual=actual,
                    limit=limit,
                    op=op,
                    unit=unit,
                    status="PASS" if ok else "FAIL",
                )
            )

        ev("P95 响应时间", t["p95"], thr.get("p95_ms"), "<=", "ms")
        ev("P99 响应时间", t["p99"], thr.get("p99_ms"), "<=", "ms")
        ev("失败率", t["fail_rate"], thr.get("error_rate_pct"), "<=", "%")
        if thr.get("min_success_rps") is not None:
            ev(
                "成功吞吐（稳态）" if steady["target_success_rps"] is not None else "成功吞吐（全程平均）",
                steady["target_success_rps"]
                if steady["target_success_rps"] is not None
                else kpi.get("success_rps_overall"),
                thr.get("min_success_rps"),
                ">=",
                "req/s",
            )

    # ---------------- 总判定
    if any(v["status"] == "FAIL" for v in V):
        verdict = ("INVALID", "实验无效", "有效性检核未通过，数据不能作为性能结论。")
    elif not E:
        verdict = ("OBSERVE", "仅观察", "未设置验收门槛，只记录观测值，不做通过与否判定。")
    elif any(e["status"] == "FAIL" for e in E):
        verdict = ("FAIL", "未通过", "至少一项门槛未达标。")
    elif any(v["status"] == "WARN" for v in V):
        verdict = ("CONDITIONAL", "有条件通过", "门槛达标，但有效性仍有待补证项目。")
    else:
        verdict = ("PASS", "通过", "门槛达标，有效性检核完整。")

    # 错误分类
    errs = []
    tf = sum(e["count"] for e in run["errors"]) or 1
    for e in sorted(run["errors"], key=lambda x: -x["count"]):
        errs.append(
            dict(
                category=classify_error(e["message"]),
                name=e["name"],
                message=e["message"],
                count=e["count"],
                share_pct=e["count"] / tf * 100,
            )
        )
    cats = defaultdict(int)
    for e in errs:
        cats[e["category"]] += e["count"]

    return dict(
        schema_version=SCHEMA_VERSION,
        generated_at=datetime.now(timezone.utc).isoformat(),
        meta=meta,
        tool=run["tool"],
        host=run.get("host"),
        series_scope=run["series_scope"],
        run=dict(start=run.get("start"), end=run.get("end"), duration_s=duration),
        load=dict(
            planned_users=planned,
            spawn_rate=load.get("spawn_rate"),
            peak_users=peak,
            ramp_up_s=ramp_s,
            warmup_s=warmup,
            min_steady_s=min_steady,
            wait_model=load.get("wait_model"),
        ),
        kpi=kpi,
        steady=steady,
        totals=dict(
            requests=total_req,
            failures=total_fail,
            fail_rate_pct=(total_fail / total_req * 100) if total_req else 0.0,
        ),
        requests=sorted(merged.values(), key=lambda r: (r["name"] != target, -r["requests"])),
        validity=V,
        evaluation=E,
        verdict=dict(code=verdict[0], label=verdict[1], reason=verdict[2]),
        errors=errs,
        error_categories=dict(cats),
        timeseries=ts,
    )


# ----------------------------------------------------------------------------- formatting
def fmt_dur(s):
    if s is None:
        return "—"
    s = int(round(s))
    m, sec = divmod(s, 60)
    h, m = divmod(m, 60)
    if h:
        return f"{h}h{m:02d}m"
    return f"{m}m{sec:02d}s" if m else f"{sec}s"


def fmt_ms(v):
    if v is None:
        return "—"
    return f"{v / 1000:.2f} s" if v >= 1000 else f"{v:.0f} ms"


def fmt_n(v, d=0):
    if v is None:
        return "—"
    return f"{v:,.{d}f}"


def tz_of(meta):
    name = (meta.get("report") or {}).get("timezone", "Asia/Shanghai")
    if ZoneInfo:
        try:
            return ZoneInfo(name), name
        except Exception:
            pass
    return timezone.utc, "UTC"


def fmt_time(epoch, tz, full=True):
    if epoch is None:
        return "—"
    d = datetime.fromtimestamp(epoch, tz)
    return d.strftime("%Y-%m-%d %H:%M:%S") if full else d.strftime("%H:%M:%S")


# ----------------------------------------------------------------------------- render
CSS = r"""
:root{color-scheme:light;--bg:#f6f6f4;--card:#fff;--ink:#191919;--ink2:#5f5f5f;--line:#e7e7e7;--axis:#c2c2c2;
--s1:#257de0;--s2:#f47230;--shade:rgba(0,0,0,.05);--good:#0aac23;--good-t:#006c10;--warn:#fbb315;--warn-t:#8a5a00;
--crit:#dc3c3d;--crit-t:#b3261e;--muted:#8a8a8a;--hl:#f2f7fd}
@media (prefers-color-scheme:dark){:root{color-scheme:dark;--bg:#111;--card:#191919;--ink:#efefef;--ink2:#9c9c9c;
--line:#303030;--axis:#474747;--s1:#338ced;--s2:#e76624;--shade:rgba(255,255,255,.06);--good-t:#53c556;--warn-t:#fbb315;
--crit-t:#f07a7a;--hl:#1d2733}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);
font:14px/1.6 "PingFang SC","Noto Sans SC","Microsoft YaHei","Noto Sans TC",system-ui,sans-serif}
.wrap{max-width:1120px;margin:0 auto;padding:32px 24px 64px}
header h1{font-size:22px;margin:0 0 4px;font-weight:700}header .sub{color:var(--ink2);font-size:13px}
.verdict{display:flex;gap:16px;align-items:center;margin:20px 0;padding:16px 20px;border-radius:10px;
background:var(--card);border-left:6px solid var(--muted)}
.verdict .badge{font-size:18px;font-weight:700;white-space:nowrap}.verdict p{margin:0;color:var(--ink2)}
.verdict.PASS{border-color:var(--good)}.verdict.PASS .badge{color:var(--good-t)}
.verdict.CONDITIONAL{border-color:var(--warn)}.verdict.CONDITIONAL .badge{color:var(--warn-t)}
.verdict.FAIL,.verdict.INVALID{border-color:var(--crit)}.verdict.FAIL .badge,.verdict.INVALID .badge{color:var(--crit-t)}
.verdict .concl{color:var(--ink);font-weight:500}
.kpis{display:grid;grid-template-columns:repeat(6,1fr);gap:12px;margin-bottom:8px}
.kpi{background:var(--card);border-radius:10px;padding:14px 16px}
.kpi .l{font-size:12px;color:var(--ink2)}.kpi .v{font-size:22px;font-weight:700;font-variant-numeric:tabular-nums;margin-top:2px}
.kpi .n{font-size:11.5px;color:var(--ink2)}
section{background:var(--card);border-radius:10px;padding:20px 22px;margin-top:16px}
section h2{font-size:16px;margin:0 0 12px;display:flex;align-items:baseline;gap:8px}
section h2 .no{color:var(--ink2);font-weight:400;font-size:13px}
table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}
th,td{text-align:left;padding:7px 10px;border-bottom:1px solid var(--line);vertical-align:top}
th{font-size:12px;color:var(--ink2);font-weight:500;white-space:nowrap}td.nw{white-space:nowrap}td.r,th.r{text-align:right}
tr.target td{background:var(--hl);font-weight:600}
.kv{display:grid;grid-template-columns:repeat(2,1fr);gap:0 32px}
.kv div{display:flex;justify-content:space-between;gap:16px;padding:6px 0;border-bottom:1px solid var(--line)}
.kv span:first-child{color:var(--ink2)}.kv span:last-child{text-align:right}
.st{display:inline-flex;align-items:center;gap:6px;font-weight:600;white-space:nowrap}
.st i{font-style:normal;display:inline-grid;place-items:center;width:18px;height:18px;border-radius:50%;color:#fff;font-size:11px}
.st.PASS{color:var(--good-t)}.st.PASS i{background:var(--good)}
.st.WARN{color:var(--warn-t)}.st.WARN i{background:var(--warn);color:#0b0b0b}
.st.FAIL{color:var(--crit-t)}.st.FAIL i{background:var(--crit)}
.charts{display:grid;grid-template-columns:1fr 1fr;gap:20px}
.chart h3{font-size:13px;margin:0 0 4px;font-weight:600}.chart .lg{font-size:12px;color:var(--ink2);display:flex;gap:14px;margin-bottom:4px}
.chart .lg b{display:inline-block;width:14px;height:2px;vertical-align:middle;margin-right:5px}
.chart svg{width:100%;height:190px;display:block;overflow:visible}
.tip{position:fixed;pointer-events:none;background:var(--card);color:var(--ink);border:1px solid var(--line);
border-radius:6px;padding:6px 9px;font-size:12px;box-shadow:0 2px 8px rgba(0,0,0,.12);display:none;z-index:9}
.note{color:var(--ink2);font-size:12.5px;margin:10px 0 0}
.empty{color:var(--ink2)}
ul.plain{margin:0;padding-left:20px}ul.plain li{margin:3px 0}
details summary{cursor:pointer;color:var(--ink2);font-size:13px;margin-top:10px}
footer{color:var(--ink2);font-size:12px;margin-top:24px;text-align:center}
@media (max-width:860px){.kpis{grid-template-columns:repeat(3,1fr)}.charts,.kv{grid-template-columns:1fr}}
@media print{body{background:#fff}section,.kpi,.verdict{border:1px solid #ddd}.tip{display:none!important}}
"""

JS = r"""
const D=JSON.parse(document.getElementById('ts-data').textContent);
const tip=document.querySelector('.tip');
function fmtT(t){const d=new Date(t*1000);return d.toLocaleTimeString('zh-CN',{hour12:false,timeZone:D.tz})}
function draw(el){
  const keys=el.dataset.keys.split(','),names=el.dataset.names.split(','),unit=el.dataset.unit||'';
  const cols=['var(--s1)','var(--s2)'];const pts=D.ts;if(!pts.length){el.innerHTML='<p class="empty">无时序数据</p>';return}
  const W=520,H=190,L=46,R=8,T=8,B=24;const x0=pts[0].t,x1=pts[pts.length-1].t;
  let ymax=0;keys.forEach(k=>pts.forEach(p=>{if(p[k]!=null&&p[k]>ymax)ymax=p[k]}));ymax=ymax||1;
  const mag=Math.pow(10,Math.floor(Math.log10(ymax)));const step=[1,2,2.5,5,10].map(s=>s*mag).find(s=>ymax/s<=5);ymax=Math.ceil(ymax/step)*step;
  const X=t=>L+(t-x0)/(x1-x0||1)*(W-L-R),Y=v=>T+(1-v/ymax)*(H-T-B);
  let s=`<svg viewBox="0 0 ${W} ${H}" preserveAspectRatio="none" role="img" aria-label="${el.dataset.title}">`;
  if(D.rampEnd){s+=`<rect x="${L}" y="${T}" width="${Math.max(0,X(D.rampEnd)-L)}" height="${H-T-B}" fill="var(--shade)"/>`;
    s+=`<text x="${L+4}" y="${T+12}" font-size="10" fill="var(--ink2)">升压</text>`}
  if(D.steadyStart){s+=`<line x1="${X(D.steadyStart)}" x2="${X(D.steadyStart)}" y1="${T}" y2="${H-B}" stroke="var(--axis)" stroke-dasharray="3 3"/>`;
    s+=`<text x="${X(D.steadyStart)+4}" y="${T+12}" font-size="10" fill="var(--ink2)">稳态采样起点</text>`}
  for(let i=0;i<=ymax/step;i++){const v=i*step,y=Y(v);
    s+=`<line x1="${L}" x2="${W-R}" y1="${y}" y2="${y}" stroke="${i?'var(--line)':'var(--axis)'}"/>`;
    s+=`<text x="${L-6}" y="${y+3}" font-size="10" text-anchor="end" fill="var(--ink2)">${v>=1000?(v/1000)+'k':+v.toFixed(2)}</text>`}
  for(let i=0;i<=4;i++){const t=x0+(x1-x0)*i/4;s+=`<text x="${X(t)}" y="${H-6}" font-size="10" text-anchor="${i==0?'start':i==4?'end':'middle'}" fill="var(--ink2)">${fmtT(t)}</text>`}
  keys.forEach((k,ki)=>{let d='',pen=false;pts.forEach(p=>{if(p[k]==null){pen=false;return}d+=(pen?'L':'M')+X(p.t).toFixed(1)+','+Y(p[k]).toFixed(1);pen=true});
    s+=`<path d="${d}" fill="none" stroke="${cols[ki]}" stroke-width="2" vector-effect="non-scaling-stroke" stroke-linejoin="round"/>`});
  s+=`<line class="xh" y1="${T}" y2="${H-B}" stroke="var(--ink2)" stroke-width="1" vector-effect="non-scaling-stroke" visibility="hidden"/>`;
  s+=`<rect x="${L}" y="${T}" width="${W-L-R}" height="${H-T-B}" fill="transparent"/></svg>`;
  el.querySelector('.plot').innerHTML=s;const svg=el.querySelector('svg'),xh=svg.querySelector('.xh');
  svg.addEventListener('mousemove',e=>{const r=svg.getBoundingClientRect();const vx=(e.clientX-r.left)/r.width*W;
    let best=pts[0];pts.forEach(p=>{if(Math.abs(X(p.t)-vx)<Math.abs(X(best.t)-vx))best=p});
    xh.setAttribute('x1',X(best.t));xh.setAttribute('x2',X(best.t));xh.setAttribute('visibility','visible');
    tip.innerHTML=`<b>${fmtT(best.t)}</b>`+keys.map((k,i)=>`<br><span style="color:${cols[i]}">━</span> ${names[i]}：${best[k]==null?'—':(+best[k]).toLocaleString('zh-CN',{maximumFractionDigits:2})} ${unit}`).join('');
    tip.style.display='block';tip.style.left=(e.clientX+14)+'px';tip.style.top=(e.clientY+14)+'px'});
  svg.addEventListener('mouseleave',()=>{tip.style.display='none';xh.setAttribute('visibility','hidden')});
}
document.querySelectorAll('.chart').forEach(draw);
"""


def st_badge(s):
    icon = {"PASS": "✓", "WARN": "!", "FAIL": "✕"}.get(s, "·")
    label = {"PASS": "通过", "WARN": "待补证", "FAIL": "未通过"}.get(s, s)
    return f'<span class="st {s}"><i>{icon}</i>{label}</span>'


def esc(v):
    return html.escape("" if v is None else str(v))


def render_html(S: dict) -> str:
    meta = S["meta"]
    tz, tzname = tz_of(meta)
    test, env = meta.get("test", {}), meta.get("environment", {})
    k, ld, sd = S["kpi"], S["load"], S["steady"]
    ttype = test.get("type", "load")
    title = test.get("name") or test.get("target_request") or "压测报告"
    v = S["verdict"]
    concl = (meta.get("conclusion") or {}).get("summary")

    def kpi(label, value, note=""):
        return (
            f'<div class="kpi"><div class="l">{esc(label)}</div>'
            f'<div class="v">{value}</div><div class="n">{esc(note)}</div></div>'
        )

    srps = sd.get("target_success_rps")
    kpis = "".join(
        [
            kpi(
                "目标成功吞吐",
                fmt_n(srps if srps is not None else k.get("success_rps_overall"), 2)
                + ' <small style="font-size:12px">req/s</small>',
                "稳态平均" if srps is not None else "全程平均（成功数÷时长）",
            ),
            kpi("P95 响应时间", fmt_ms(k.get("p95_ms")), k.get("latency_scope", "")),
            kpi("P99 响应时间", fmt_ms(k.get("p99_ms")), k.get("latency_scope", "")),
            kpi(
                "失败率",
                (f'{k["fail_rate_pct"]:.2f}%' if k else "—"),
                f'{fmt_n(k.get("failures"))} / {fmt_n(k.get("requests"))} 次' if k else "",
            ),
            kpi(
                "峰值 / 计划用户",
                f'{fmt_n(ld["peak_users"])} / {fmt_n(ld["planned_users"])}',
                f'升压 {fmt_dur(ld["ramp_up_s"])}',
            ),
            kpi(
                "有效采样",
                fmt_dur(sd.get("window_s")),
                f'要求 ≥ {fmt_dur(ld["min_steady_s"])}' if ttype != "smoke" else "冒烟不要求",
            ),
        ]
    )

    cond = [
        ("测试类型", TEST_TYPE_LABEL.get(ttype, ttype)),
        ("目标请求", test.get("target_request")),
        ("环境", env.get("name")),
        ("服务版本", env.get("service_version")),
        ("目标地址", env.get("endpoint") or S.get("host")),
        ("资源规格", env.get("resources")),
        ("压测工具", S["tool"] + (f'（{meta["tool_version"]}）' if meta.get("tool_version") else "")),
        ("负载模型", (meta.get("load") or {}).get("model")),
        ("计划用户 / 启动速率", f'{fmt_n(ld["planned_users"])} 人 / {ld["spawn_rate"] or "—"} 人/秒'),
        ("等待模型", ld.get("wait_model")),
        ("数据规模", (meta.get("data") or {}).get("summary")),
        ("账号", (meta.get("data") or {}).get("accounts")),
        ("开始", f'{fmt_time(S["run"]["start"], tz)}（{tzname}）'),
        ("结束", fmt_time(S["run"]["end"], tz)),
        ("总时长", fmt_dur(S["run"]["duration_s"])),
        ("延迟口径", test.get("latency_source")),
    ]
    cond_html = "".join(
        f"<div><span>{esc(a)}</span><span>{esc(b) if b not in (None, '') else '—'}</span></div>"
        for a, b in cond
    )

    val_rows = "".join(
        f'<tr><td>{esc(x["item"])}</td><td>{st_badge(x["status"])}</td><td>{esc(x["detail"])}</td></tr>'
        for x in S["validity"]
    )
    if S["evaluation"]:
        ev_rows = "".join(
            f'<tr><td>{esc(e["metric"])}</td><td class="r">{fmt_n(e["actual"], 2 if e["unit"] in ("%", "req/s") else 0)} {e["unit"]}</td>'
            f'<td class="r">{e["op"]} {fmt_n(e["limit"], 2 if e["unit"] in ("%", "req/s") else 0)} {e["unit"]}</td><td>{st_badge(e["status"])}</td></tr>'
            for e in S["evaluation"]
        )
        src = (meta.get("thresholds") or {}).get("source")
        ev_html = (
            f'<table><tr><th>指标（目标请求）</th><th class="r">实测</th><th class="r">门槛</th><th>结果</th></tr>{ev_rows}</table>'
            f'<p class="note">门槛来源：{esc(src or "未注明（需业务确认后方可视为验收标准）")}</p>'
        )
    else:
        ev_html = '<p class="empty">未设置门槛（meta.thresholds）。本报告只呈现观测值。</p>'

    tgt = test.get("target_request")
    req_rows = "".join(
        f'<tr class="{"target" if r["name"] == tgt else ""}"><td>{esc(r["name"])}{" ◀ 目标" if r["name"] == tgt else ""}</td>'
        f'<td class="r">{fmt_n(r["requests"])}</td><td class="r">{fmt_n(r["failures"])}</td><td class="r">{r["fail_rate"]:.2f}%</td>'
        f'<td class="r">{fmt_ms(r["p50"])}</td><td class="r">{fmt_ms(r["p95"])}</td><td class="r">{fmt_ms(r["p99"])}</td><td class="r">{fmt_ms(r["max"])}</td></tr>'
        for r in S["requests"]
    )

    if S["errors"]:
        cat_txt = "、".join(
            f"{c} {n:,} 次" for c, n in sorted(S["error_categories"].items(), key=lambda x: -x[1])
        )
        err_rows = "".join(
            f'<tr><td class="nw">{esc(e["category"])}</td><td>{esc(e["name"])}</td><td style="word-break:break-all">{esc(e["message"][:220])}</td>'
            f'<td class="r">{fmt_n(e["count"])}</td><td class="r">{e["share_pct"]:.1f}%</td></tr>'
            for e in S["errors"][:20]
        )
        err_html = (
            f'<p style="margin-top:0">分类汇总：{esc(cat_txt)}</p><table><tr><th>类别</th><th>请求</th><th>错误信息</th>'
            f'<th class="r">次数</th><th class="r">占比</th></tr>{err_rows}</table>'
        )
    else:
        err_html = '<p class="empty">无失败记录。仍需确认 GraphQL errors / 业务失败是否已计入失败统计。</p>'

    obs = meta.get("server_observation") or {}
    obs_items = [
        (a, obs.get(b))
        for a, b in (
            ("CPU", "cpu"),
            ("内存", "memory"),
            ("重启 / 副本", "restarts"),
            ("错误日志", "logs"),
            ("数据库 / 下游", "dependencies"),
        )
    ]
    if any(b for _, b in obs_items) or obs.get("summary"):
        obs_html = (
            (f'<p style="margin-top:0">{esc(obs.get("summary"))}</p>' if obs.get("summary") else "")
            + '<div class="kv">'
            + "".join(f"<div><span>{esc(a)}</span><span>{esc(b) or '未获取'}</span></div>" for a, b in obs_items)
            + "</div>"
        )
        if obs.get("source"):
            obs_html += f'<p class="note">来源：{esc(obs["source"])}</p>'
    else:
        obs_html = '<p class="empty">未获取同时间窗的服务端数据。本报告的瓶颈判断仅限客户端观察，不得推论根因。</p>'
    lg = meta.get("load_generator") or {}
    if lg.get("summary"):
        obs_html += f'<p class="note">压测机：{esc(lg["summary"])}</p>'

    c = meta.get("conclusion") or {}

    def li(items):
        return (
            "<ul class='plain'>" + "".join(f"<li>{esc(i)}</li>" for i in items) + "</ul>"
            if items
            else '<p class="empty">（未填）</p>'
        )

    concl_html = (
        f'<p style="margin-top:0"><b>适用范围：</b>{esc(c.get("scope") or "未填")}</p>'
        f'<p><b>观察与结论</b></p>{li(c.get("findings"))}<p><b>限制</b></p>{li(c.get("limitations"))}'
        f'<p><b>下一步</b></p>{li(c.get("next_steps"))}'
        f'<p class="note">基线状态：{esc(c.get("baseline_status") or "unestablished")}</p>'
    )

    scope_note = (
        "时序为全部请求（Aggregated），不是单一目标请求；目标请求的稳态吞吐需用 --csv-full-history 或逐笔样本。"
        if S["series_scope"] == "aggregated"
        else "时序含目标请求（成功）吞吐。"
    )
    if S["series_scope"].endswith("target"):
        ch_rps = (
            '<div class="chart" data-keys="rps,target_rps" data-names="全部请求,目标成功" data-unit="req/s" data-title="吞吐">'
            '<h3>吞吐（req/s）</h3><div class="lg"><span><b style="background:var(--s1)"></b>全部请求</span><span><b style="background:var(--s2)"></b>目标成功</span></div><div class="plot"></div></div>'
        )
    else:
        ch_rps = (
            '<div class="chart" data-keys="rps" data-names="全部请求" data-unit="req/s" data-title="吞吐">'
            '<h3>吞吐：全部请求（req/s）</h3><div class="lg"></div><div class="plot"></div></div>'
        )
    charts = (
        '<div class="chart" data-keys="users" data-names="用户数" data-unit="人" data-title="用户数">'
        '<h3>并发用户数</h3><div class="lg"></div><div class="plot"></div></div>'
        + ch_rps
        + '<div class="chart" data-keys="p50,p95" data-names="P50,P95" data-unit="ms" data-title="响应时间">'
        '<h3>响应时间（ms，全部请求）</h3><div class="lg"><span><b style="background:var(--s1)"></b>P50</span><span><b style="background:var(--s2)"></b>P95</span></div><div class="plot"></div></div>'
        '<div class="chart" data-keys="fail_s" data-names="失败/秒" data-unit="次/s" data-title="失败">'
        '<h3>失败数（次/秒）</h3><div class="lg"></div><div class="plot"></div></div>'
    )
    ts_rows = "".join(
        f'<tr><td>{fmt_time(p["t"], tz, False)}</td><td class="r">{fmt_n(p.get("users"))}</td><td class="r">{fmt_n(p.get("rps"), 1)}</td>'
        f'<td class="r">{fmt_n(p.get("fail_s"), 2)}</td><td class="r">{fmt_n(p.get("p50"))}</td><td class="r">{fmt_n(p.get("p95"))}</td></tr>'
        for p in S["timeseries"]
    )
    ts_json = json.dumps(
        dict(
            tz=tzname,
            rampEnd=(S["run"]["start"] + ld["ramp_up_s"]) if ld["ramp_up_s"] else None,
            steadyStart=sd.get("window_start"),
            ts=[
                {
                    kk: p.get(kk)
                    for kk in ("t", "users", "rps", "fail_s", "p50", "p95", "target_rps", "target_p95")
                }
                for p in S["timeseries"]
            ],
        ),
        ensure_ascii=False,
    )
    arts = meta.get("artifacts") or []
    sub = " · ".join(
        x
        for x in [
            TEST_TYPE_LABEL.get(ttype, ttype),
            env.get("name"),
            fmt_time(S["run"]["start"], tz)[:16],
            (meta.get("report") or {}).get("author"),
        ]
        if x
    )

    return f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}｜压测报告</title><style>{CSS}</style></head><body><div class="wrap">
<header><h1>{esc(title)}</h1><div class="sub">{esc(sub)}</div></header>
<div class="verdict {v['code']}"><div class="badge">{esc(v['label'])}</div><div>
{f'<p class="concl">{esc(concl)}</p>' if concl else ''}<p>{esc(v['reason'])}</p></div></div>
<div class="kpis">{kpis}</div>
<p class="note">KPI 均为目标请求「{esc(tgt)}」；延迟为{esc(k.get('latency_scope', '—'))}，失败率含 HTTP 错误行。</p>
<section><h2><span class="no">1</span>测试条件</h2><div class="kv">{cond_html}</div></section>
<section><h2><span class="no">2</span>实验有效性检核</h2><table><tr><th>检核项目</th><th>结果</th><th>说明</th></tr>{val_rows}</table>
<p class="note">任一项「未通过」时，整份报告判定为实验无效；「待补证」不影响门槛判定，但结论需注明限制。</p></section>
<section><h2><span class="no">3</span>门槛评估</h2>{ev_html}</section>
<section><h2><span class="no">4</span>时序趋势</h2><div class="charts">{charts}</div>
<p class="note">灰底为升压区间；虚线之后为稳态采样区（升压完成 + 预热 {ld['warmup_s']:g}s）。{esc(scope_note)}
稳态全部请求：平均 {fmt_n(sd.get('total_rps'), 1)} req/s、P95 中位 {fmt_ms(sd.get('total_p95_ms'))}。</p>
<details><summary>时序数据表</summary><table><tr><th>时间</th><th class="r">用户</th><th class="r">req/s</th><th class="r">失败/s</th><th class="r">P50 ms</th><th class="r">P95 ms</th></tr>{ts_rows}</table></details></section>
<section><h2><span class="no">5</span>请求明细</h2><table><tr><th>请求</th><th class="r">请求数</th><th class="r">失败</th><th class="r">失败率</th>
<th class="r">P50</th><th class="r">P95</th><th class="r">P99</th><th class="r">Max</th></tr>{req_rows}</table>
<p class="note">同名请求的成功行与错误行已合并计数；延迟取成功行。全部请求合计 {fmt_n(S['totals']['requests'])} 次、失败 {fmt_n(S['totals']['failures'])} 次（{S['totals']['fail_rate_pct']:.2f}%）。</p></section>
<section><h2><span class="no">6</span>错误分析</h2>{err_html}</section>
<section><h2><span class="no">7</span>服务端与压测机观测</h2>{obs_html}</section>
<section><h2><span class="no">8</span>结论、限制与下一步</h2>{concl_html}</section>
<section><h2><span class="no">附</span>产物与口径</h2><ul class="plain">
{''.join(f'<li>{esc(a)}</li>' for a in arts) or '<li>（未登记原始产物位置）</li>'}
<li>报告生成：loadreport v{SCHEMA_VERSION}，来源工具 {esc(S['tool'])}，时区 {esc(tzname)}</li>
<li>P95/P99 为目标请求全程分位数；不可把多个请求的 P95 相加当作流程耗时。</li></ul></section>
<footer>本报告由原始产物自动计算；结论栏由测试人员填写并对其负责。</footer></div>
<div class="tip"></div><script type="application/json" id="ts-data">{ts_json}</script><script>{JS}</script></body></html>"""


# ----------------------------------------------------------------------------- main
def main(argv=None):
    ap = argparse.ArgumentParser(description="工具无关的压测报告生成器")
    ap.add_argument("--format", required=True, choices=sorted(ADAPTERS))
    ap.add_argument("--input", required=True, help="原始产物路径（locust-csv 传前缀）")
    ap.add_argument("--meta", help="meta.yaml / meta.json")
    ap.add_argument("--out", help="输出目录（生成 report.html 与 summary.json）")
    ap.add_argument("--list-requests", action="store_true", help="仅列出原始产物中的请求名及计数，不生成报告")
    a = ap.parse_args(argv)

    if a.list_requests:
        run = ADAPTERS[a.format](a.input, None)
        merged = merge_by_name(run["rows"])
        print(f"工具：{run['tool']} | 请求种类：{len(merged)}")
        for r in sorted(merged.values(), key=lambda x: -x["requests"]):
            print(
                f"  - {r['name']} | requests={r['requests']} | success={r['success']} "
                f"| failures={r['failures']} ({r['fail_rate']:.2f}%) | split_rows={r['split_rows']}"
            )
        return 0

    if not a.out:
        ap.error("生成报告时必须指定 --out <输出目录>（若仅探测请求名请加 --list-requests）")

    meta = load_meta(a.meta)
    target = (meta.get("test") or {}).get("target_request")
    run = ADAPTERS[a.format](a.input, target)
    S = analyze(run, meta)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "summary.json").write_text(json.dumps(S, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    (out / "report.html").write_text(render_html(S), encoding="utf-8")
    v = S["verdict"]
    print(f"[{v['code']}] {v['label']}：{v['reason']}")
    for x in S["validity"]:
        if x["status"] != "PASS":
            print(f"  - {x['status']} {x['item']}：{x['detail']}")
    print(f"输出：{out / 'report.html'}、{out / 'summary.json'}")
    return 0 if v["code"] in ("PASS", "CONDITIONAL", "OBSERVE") else 2


if __name__ == "__main__":
    sys.exit(main())
