#![forbid(unsafe_code)]

use std::collections::{BTreeMap, BTreeSet};

use crate::json::JsonValue;

pub mod json {
    use std::collections::BTreeMap;

    #[derive(Debug, Clone, PartialEq)]
    pub enum JsonValue {
        Null,
        Bool(bool),
        Int(i64),
        Float(f64),
        Str(String),
        Array(Vec<JsonValue>),
        Object(BTreeMap<String, JsonValue>),
    }

    impl JsonValue {
        pub fn as_str(&self) -> Option<&str> {
            match self {
                JsonValue::Str(s) => Some(s.as_str()),
                _ => None,
            }
        }

        pub fn as_f64(&self) -> Option<f64> {
            match self {
                JsonValue::Float(f) => Some(*f),
                JsonValue::Int(i) => Some(*i as f64),
                _ => None,
            }
        }

        pub fn as_i64(&self) -> Option<i64> {
            match self {
                JsonValue::Int(i) => Some(*i),
                JsonValue::Float(f) if f.is_finite() && f.fract() == 0.0 => Some(*f as i64),
                _ => None,
            }
        }

        pub fn as_array(&self) -> Option<&[JsonValue]> {
            match self {
                JsonValue::Array(a) => Some(a.as_slice()),
                _ => None,
            }
        }

        pub fn as_object(&self) -> Option<&BTreeMap<String, JsonValue>> {
            match self {
                JsonValue::Object(m) => Some(m),
                _ => None,
            }
        }

        pub fn to_json_string(&self) -> String {
            let mut out = String::new();
            self.write_json(&mut out);
            out
        }

        fn write_json(&self, out: &mut String) {
            match self {
                JsonValue::Null => out.push_str("null"),
                JsonValue::Bool(b) => out.push_str(if *b { "true" } else { "false" }),
                JsonValue::Int(i) => out.push_str(&format!("{i}")),
                JsonValue::Float(n) => {
                    if !n.is_finite() {
                        out.push_str("null");
                    } else if *n == 0.0 {
                        out.push_str("0.0");
                    } else {
                        let s = format!("{n}");
                        out.push_str(&s);
                        if !s.contains('.') && !s.contains('e') && !s.contains('E') {
                            out.push_str(".0");
                        }
                    }
                }
                JsonValue::Str(s) => write_escaped_str(s, out),
                JsonValue::Array(arr) => {
                    out.push('[');
                    for (i, item) in arr.iter().enumerate() {
                        if i > 0 {
                            out.push(',');
                        }
                        item.write_json(out);
                    }
                    out.push(']');
                }
                JsonValue::Object(map) => {
                    out.push('{');
                    for (i, (k, v)) in map.iter().enumerate() {
                        if i > 0 {
                            out.push(',');
                        }
                        write_escaped_str(k, out);
                        out.push(':');
                        v.write_json(out);
                    }
                    out.push('}');
                }
            }
        }
    }

    fn write_escaped_str(s: &str, out: &mut String) {
        out.push('"');
        for ch in s.chars() {
            match ch {
                '"' => out.push_str("\\\""),
                '\\' => out.push_str("\\\\"),
                '\n' => out.push_str("\\n"),
                '\r' => out.push_str("\\r"),
                '\t' => out.push_str("\\t"),
                c if (c as u32) < 0x20 => out.push_str(&format!("\\u{:04x}", c as u32)),
                c => out.push(c),
            }
        }
        out.push('"');
    }

    struct Parser<'a> {
        bytes: &'a [u8],
        pos: usize,
    }

    impl<'a> Parser<'a> {
        fn new(s: &'a str) -> Self {
            Self {
                bytes: s.as_bytes(),
                pos: 0,
            }
        }

        fn skip_ws(&mut self) {
            while self.pos < self.bytes.len() && self.bytes[self.pos].is_ascii_whitespace() {
                self.pos += 1;
            }
        }

        fn peek(&self) -> Option<u8> {
            self.bytes.get(self.pos).copied()
        }

        fn next(&mut self) -> Option<u8> {
            let b = self.peek()?;
            self.pos += 1;
            Some(b)
        }

        fn parse_value(&mut self) -> Result<JsonValue, String> {
            self.skip_ws();
            match self.peek() {
                Some(b'"') => self.parse_string().map(JsonValue::Str),
                Some(b'{') => self.parse_object(),
                Some(b'[') => self.parse_array(),
                Some(b't') => self.parse_literal(b"true", JsonValue::Bool(true)),
                Some(b'f') => self.parse_literal(b"false", JsonValue::Bool(false)),
                Some(b'n') => self.parse_literal(b"null", JsonValue::Null),
                Some(b'-') | Some(b'0'..=b'9') => self.parse_number(),
                Some(c) => Err(format!("Unexpected character '{}' at {}", c as char, self.pos)),
                None => Err("Unexpected end of JSON".to_string()),
            }
        }

        fn parse_literal(&mut self, lit: &[u8], val: JsonValue) -> Result<JsonValue, String> {
            if self.bytes[self.pos..].starts_with(lit) {
                self.pos += lit.len();
                Ok(val)
            } else {
                Err(format!("Invalid literal at {}", self.pos))
            }
        }

        fn parse_string(&mut self) -> Result<String, String> {
            if self.next() != Some(b'"') {
                return Err("Expected '\"'".to_string());
            }
            let mut out = String::new();
            while let Some(b) = self.next() {
                match b {
                    b'"' => return Ok(out),
                    b'\\' => match self.next() {
                        Some(b'"') => out.push('"'),
                        Some(b'\\') => out.push('\\'),
                        Some(b'/') => out.push('/'),
                        Some(b'b') => out.push('\u{0008}'),
                        Some(b'f') => out.push('\u{000c}'),
                        Some(b'n') => out.push('\n'),
                        Some(b'r') => out.push('\r'),
                        Some(b't') => out.push('\t'),
                        Some(b'u') => {
                            let hex = self.read_hex4()?;
                            if (0xD800..=0xDBFF).contains(&hex) {
                                if self.next() != Some(b'\\') || self.next() != Some(b'u') {
                                    return Err("Invalid UTF-16 surrogate pair".to_string());
                                }
                                let low = self.read_hex4()?;
                                let code = 0x10000
                                    + (((hex as u32 - 0xD800) << 10) | (low as u32 - 0xDC00));
                                let ch = char::from_u32(code).ok_or("Invalid codepoint")?;
                                out.push(ch);
                            } else {
                                let ch = char::from_u32(hex as u32).ok_or("Invalid codepoint")?;
                                out.push(ch);
                            }
                        }
                        _ => return Err("Invalid escape sequence".to_string()),
                    },
                    c if c < 0x80 => out.push(c as char),
                    _ => {
                        self.pos -= 1;
                        let rest = std::str::from_utf8(&self.bytes[self.pos..])
                            .map_err(|_| "Invalid UTF-8".to_string())?;
                        let ch = rest.chars().next().ok_or("EOF in string")?;
                        self.pos += ch.len_utf8();
                        out.push(ch);
                    }
                }
            }
            Err("Unterminated string".to_string())
        }

        fn read_hex4(&mut self) -> Result<u16, String> {
            let mut val: u16 = 0;
            for _ in 0..4 {
                let b = self.next().ok_or("Unexpected EOF in \\uXXXX")?;
                let d = match b {
                    b'0'..=b'9' => (b - b'0') as u16,
                    b'a'..=b'f' => (b - b'a' + 10) as u16,
                    b'A'..=b'F' => (b - b'A' + 10) as u16,
                    _ => return Err("Invalid hex digit".to_string()),
                };
                val = (val << 4) | d;
            }
            Ok(val)
        }

        fn parse_number(&mut self) -> Result<JsonValue, String> {
            let start = self.pos;
            if self.peek() == Some(b'-') {
                self.pos += 1;
            }
            let mut is_float = false;
            while matches!(self.peek(), Some(b'0'..=b'9')) {
                self.pos += 1;
            }
            if self.peek() == Some(b'.') {
                is_float = true;
                self.pos += 1;
                while matches!(self.peek(), Some(b'0'..=b'9')) {
                    self.pos += 1;
                }
            }
            if matches!(self.peek(), Some(b'e') | Some(b'E')) {
                is_float = true;
                self.pos += 1;
                if matches!(self.peek(), Some(b'+') | Some(b'-')) {
                    self.pos += 1;
                }
                while matches!(self.peek(), Some(b'0'..=b'9')) {
                    self.pos += 1;
                }
            }
            let s = std::str::from_utf8(&self.bytes[start..self.pos])
                .map_err(|_| "Invalid number".to_string())?;
            if is_float {
                let f: f64 = s.parse().map_err(|_| format!("Invalid float: {s}"))?;
                Ok(JsonValue::Float(f))
            } else {
                let i: i64 = s.parse().map_err(|_| format!("Invalid int: {s}"))?;
                Ok(JsonValue::Int(i))
            }
        }

        fn parse_array(&mut self) -> Result<JsonValue, String> {
            self.next();
            let mut arr = Vec::new();
            self.skip_ws();
            if self.peek() == Some(b']') {
                self.next();
                return Ok(JsonValue::Array(arr));
            }
            loop {
                arr.push(self.parse_value()?);
                self.skip_ws();
                match self.next() {
                    Some(b',') => continue,
                    Some(b']') => return Ok(JsonValue::Array(arr)),
                    _ => return Err("Expected ',' or ']' in array".to_string()),
                }
            }
        }

        fn parse_object(&mut self) -> Result<JsonValue, String> {
            self.next();
            let mut map = BTreeMap::new();
            self.skip_ws();
            if self.peek() == Some(b'}') {
                self.next();
                return Ok(JsonValue::Object(map));
            }
            loop {
                self.skip_ws();
                let key = self.parse_string()?;
                self.skip_ws();
                if self.next() != Some(b':') {
                    return Err("Expected ':' in object".to_string());
                }
                let val = self.parse_value()?;
                map.insert(key, val);
                self.skip_ws();
                match self.next() {
                    Some(b',') => continue,
                    Some(b'}') => return Ok(JsonValue::Object(map)),
                    _ => return Err("Expected ',' or '}' in object".to_string()),
                }
            }
        }
    }

    pub fn parse_json(s: &str) -> Result<JsonValue, String> {
        let mut p = Parser::new(s);
        let val = p.parse_value()?;
        p.skip_ws();
        if p.pos != p.bytes.len() {
            return Err("Trailing data after JSON value".to_string());
        }
        Ok(val)
    }
}

fn round4(v: f64) -> f64 {
    (v * 10000.0).round() / 10000.0
}

pub fn compute_habit_diff(target_spec: &[JsonValue], actual_log: &[JsonValue]) -> JsonValue {
    let mut actual_counts: BTreeMap<String, i64> = BTreeMap::new();
    let mut actual_mins: BTreeMap<String, i64> = BTreeMap::new();
    let mut target_names: BTreeSet<String> = BTreeSet::new();

    for entry in actual_log {
        let Some(m) = entry.as_object() else {
            continue;
        };
        let habit = m.get("habit").and_then(|v| v.as_str()).unwrap_or("").trim();
        if habit.is_empty() {
            continue;
        }
        let count = m.get("count").and_then(|v| v.as_i64()).unwrap_or(1).max(0);
        let mins = m.get("minutes").and_then(|v| v.as_i64()).unwrap_or(0).max(0);
        *actual_counts.entry(habit.to_string()).or_insert(0) += count;
        *actual_mins.entry(habit.to_string()).or_insert(0) += mins;
    }

    let mut targets: BTreeMap<String, (i64, i64, String)> = BTreeMap::new();
    for spec in target_spec {
        let Some(m) = spec.as_object() else {
            continue;
        };
        let habit = m.get("habit").and_then(|v| v.as_str()).unwrap_or("").trim();
        if habit.is_empty() {
            continue;
        }
        let t_count = m.get("target_count").and_then(|v| v.as_i64()).unwrap_or(1).max(1);
        let min_mins = m.get("min_minutes").and_then(|v| v.as_i64()).unwrap_or(0).max(0);
        let domain = m
            .get("domain")
            .and_then(|v| v.as_str())
            .unwrap_or("general")
            .to_string();
        target_names.insert(habit.to_string());
        targets.insert(habit.to_string(), (t_count, min_mins, domain));
    }

    let mut patches: Vec<JsonValue> = Vec::new();
    let mut aligned_count: i64 = 0;
    let mut needs_patch_count: i64 = 0;
    let mut deficit_sum = 0.0f64;

    for (habit, (t_count, min_mins, domain)) in &targets {
        let a_count = *actual_counts.get(habit).unwrap_or(&0);
        let a_mins = *actual_mins.get(habit).unwrap_or(&0);
        let delta_count = (*t_count - a_count).max(0);
        let delta_minutes = (*min_mins - a_mins).max(0);
        let (action, status) = if delta_count == 0 && delta_minutes == 0 {
            aligned_count += 1;
            ("aligned", "ok")
        } else if a_count == 0 {
            needs_patch_count += 1;
            ("adjust_target_down", "needs_patch")
        } else {
            needs_patch_count += 1;
            ("add_micro_session", "needs_patch")
        };
        let ratio = (delta_count as f64) / (*t_count as f64);
        deficit_sum += ratio.min(1.0);

        let mut p = BTreeMap::new();
        p.insert("habit".to_string(), JsonValue::Str(habit.clone()));
        p.insert("domain".to_string(), JsonValue::Str(domain.clone()));
        p.insert("action".to_string(), JsonValue::Str(action.to_string()));
        p.insert("status".to_string(), JsonValue::Str(status.to_string()));
        p.insert("target_count".to_string(), JsonValue::Int(*t_count));
        p.insert("actual_count".to_string(), JsonValue::Int(a_count));
        p.insert("delta_count".to_string(), JsonValue::Int(delta_count));
        p.insert("delta_minutes".to_string(), JsonValue::Int(delta_minutes));
        patches.push(JsonValue::Object(p));
    }

    let unplanned_logged = actual_counts
        .keys()
        .filter(|k| !target_names.contains(*k))
        .count() as i64;
    let total_habits = targets.len() as i64;
    let alignment_rate = if total_habits == 0 {
        1.0
    } else {
        round4(aligned_count as f64 / total_habits as f64)
    };
    let drift_score = if total_habits == 0 {
        0.0
    } else {
        round4(deficit_sum / total_habits as f64)
    };

    let mut summary = BTreeMap::new();
    summary.insert("total_habits".to_string(), JsonValue::Int(total_habits));
    summary.insert("aligned".to_string(), JsonValue::Int(aligned_count));
    summary.insert("needs_patch".to_string(), JsonValue::Int(needs_patch_count));
    summary.insert("unplanned_logged".to_string(), JsonValue::Int(unplanned_logged));
    summary.insert("alignment_rate".to_string(), JsonValue::Float(alignment_rate));
    summary.insert("drift_score".to_string(), JsonValue::Float(drift_score));

    let mut out = BTreeMap::new();
    out.insert("shame_free".to_string(), JsonValue::Bool(true));
    out.insert("plan_summary".to_string(), JsonValue::Object(summary));
    out.insert("patches".to_string(), JsonValue::Array(patches));
    JsonValue::Object(out)
}

fn higuchi_dimension(values: &[f64], k_max: usize) -> f64 {
    let n = values.len();
    let max_k = k_max.min(n / 2).max(1);
    if n < 4 || max_k < 2 {
        return 1.0;
    }
    let mut xs: Vec<f64> = Vec::new();
    let mut ys: Vec<f64> = Vec::new();

    for k in 1..=max_k {
        let mut lm_sum = 0.0f64;
        let mut lm_count = 0usize;
        for m in 0..k {
            let max_i = (n - 1 - m) / k;
            if max_i == 0 {
                continue;
            }
            let mut diff_sum = 0.0f64;
            for i in 1..=max_i {
                diff_sum += (values[m + i * k] - values[m + (i - 1) * k]).abs();
            }
            let norm = (n - 1) as f64 / ((max_i as f64) * (k as f64));
            let lm = (diff_sum * norm) / (k as f64);
            lm_sum += lm;
            lm_count += 1;
        }
        let lk = if lm_count > 0 {
            lm_sum / (lm_count as f64)
        } else {
            0.0
        };
        if lk > 1e-12 {
            xs.push((1.0 / (k as f64)).ln());
            ys.push(lk.ln());
        }
    }

    if xs.len() < 2 {
        return 1.0;
    }
    let mean_x = xs.iter().sum::<f64>() / (xs.len() as f64);
    let mean_y = ys.iter().sum::<f64>() / (ys.len() as f64);
    let mut num = 0.0f64;
    let mut den = 0.0f64;
    for (x, y) in xs.iter().zip(ys.iter()) {
        num += (x - mean_x) * (y - mean_y);
        den += (x - mean_x) * (x - mean_x);
    }
    if den.abs() < 1e-12 {
        return 1.0;
    }
    let slope = num / den;
    slope.clamp(1.0, 2.0)
}

fn normalized_shannon_entropy(values: &[f64]) -> f64 {
    if values.len() < 2 {
        return 0.0;
    }
    let min_v = values.iter().copied().fold(f64::INFINITY, f64::min);
    let max_v = values.iter().copied().fold(f64::NEG_INFINITY, f64::max);
    let span = max_v - min_v;
    if span <= 1e-12 {
        return 0.0;
    }
    let mut bins = [0usize; 4];
    for &v in values {
        let idx = (((v - min_v) / span) * 4.0).floor() as usize;
        bins[idx.min(3)] += 1;
    }
    let n = values.len() as f64;
    let mut h = 0.0f64;
    for &c in &bins {
        if c > 0 {
            let p = (c as f64) / n;
            h -= p * p.ln();
        }
    }
    (h / 4.0f64.ln()).clamp(0.0, 1.0)
}

pub fn score_higuchi_fractal(
    series_by_domain: &BTreeMap<String, JsonValue>,
    k_max: usize,
) -> JsonValue {
    let mut domains: Vec<JsonValue> = Vec::new();
    let mut dim_sum = 0.0f64;
    let mut ent_sum = 0.0f64;

    for (domain, val) in series_by_domain {
        let vals: Vec<f64> = val
            .as_array()
            .unwrap_or(&[])
            .iter()
            .filter_map(|v| v.as_f64())
            .filter(|v| v.is_finite())
            .collect();
        let (dim, ent, stability) = if vals.len() < 4 {
            (1.0, 0.0, "insufficient_data")
        } else {
            let d = round4(higuchi_dimension(&vals, k_max));
            let e = round4(normalized_shannon_entropy(&vals));
            let st = if d <= 1.35 {
                "stable"
            } else if d <= 1.65 {
                "moderate_drift"
            } else {
                "chaotic"
            };
            (d, e, st)
        };
        dim_sum += dim;
        ent_sum += ent;
        let mut d_obj = BTreeMap::new();
        d_obj.insert("domain".to_string(), JsonValue::Str(domain.clone()));
        d_obj.insert("samples".to_string(), JsonValue::Int(vals.len() as i64));
        d_obj.insert("fractal_dimension".to_string(), JsonValue::Float(dim));
        d_obj.insert("shannon_entropy".to_string(), JsonValue::Float(ent));
        d_obj.insert("stability".to_string(), JsonValue::Str(stability.to_string()));
        domains.push(JsonValue::Object(d_obj));
    }

    let count = domains.len() as i64;
    let mean_dim = if count == 0 {
        1.0
    } else {
        round4(dim_sum / (count as f64))
    };
    let mean_ent = if count == 0 {
        0.0
    } else {
        round4(ent_sum / (count as f64))
    };

    let mut out = BTreeMap::new();
    out.insert("domain_count".to_string(), JsonValue::Int(count));
    out.insert("mean_fractal_dimension".to_string(), JsonValue::Float(mean_dim));
    out.insert("mean_entropy".to_string(), JsonValue::Float(mean_ent));
    out.insert("domains".to_string(), JsonValue::Array(domains));
    JsonValue::Object(out)
}

pub fn audit_imago_alignment(
    declared_values: &[JsonValue],
    actual_time: &[JsonValue],
    stake_usd: f64,
    loss_aversion_lambda: f64,
) -> JsonValue {
    let mut target_raw: BTreeMap<String, f64> = BTreeMap::new();
    for item in declared_values {
        let Some(m) = item.as_object() else {
            continue;
        };
        let dom = m.get("domain").and_then(|v| v.as_str()).unwrap_or("").trim();
        if dom.is_empty() {
            continue;
        }
        let share = m.get("target_share").and_then(|v| v.as_f64()).unwrap_or(0.0).max(0.0);
        *target_raw.entry(dom.to_string()).or_insert(0.0) += share;
    }

    let mut actual_raw: BTreeMap<String, f64> = BTreeMap::new();
    for item in actual_time {
        let Some(m) = item.as_object() else {
            continue;
        };
        let dom = m.get("domain").and_then(|v| v.as_str()).unwrap_or("").trim();
        if dom.is_empty() {
            continue;
        }
        let hours = m.get("hours").and_then(|v| v.as_f64()).unwrap_or(0.0).max(0.0);
        *actual_raw.entry(dom.to_string()).or_insert(0.0) += hours;
    }

    let mut all_domains: BTreeSet<String> = BTreeSet::new();
    for k in target_raw.keys() {
        all_domains.insert(k.clone());
    }
    for k in actual_raw.keys() {
        all_domains.insert(k.clone());
    }

    let t_total: f64 = target_raw.values().sum();
    let a_total: f64 = actual_raw.values().sum();

    let mut l1_sum = 0.0f64;
    let mut domain_diffs: Vec<JsonValue> = Vec::new();
    for dom in &all_domains {
        let t_share = if t_total > 0.0 {
            target_raw.get(dom).copied().unwrap_or(0.0) / t_total
        } else {
            0.0
        };
        let a_share = if a_total > 0.0 {
            actual_raw.get(dom).copied().unwrap_or(0.0) / a_total
        } else {
            0.0
        };
        let delta = a_share - t_share;
        l1_sum += delta.abs();

        let mut dd = BTreeMap::new();
        dd.insert("domain".to_string(), JsonValue::Str(dom.clone()));
        dd.insert("target_share".to_string(), JsonValue::Float(round4(t_share)));
        dd.insert("actual_share".to_string(), JsonValue::Float(round4(a_share)));
        dd.insert("delta_share".to_string(), JsonValue::Float((delta * 10000.0).round() / 10000.0));
        domain_diffs.push(JsonValue::Object(dd));
    }

    let imago_drift = if all_domains.is_empty() {
        0.0
    } else {
        round4((l1_sum / 2.0).clamp(0.0, 1.0))
    };
    let imago_alignment = round4(1.0 - imago_drift);
    let safe_stake = stake_usd.max(0.0);
    let safe_lambda = loss_aversion_lambda.max(1.0);
    let effective_psychological_stake = round4(safe_stake * safe_lambda);
    let at_risk_stake_usd = round4(safe_stake * imago_drift);
    let recommended_action = if imago_drift <= 0.15 {
        "aligned"
    } else if imago_drift <= 0.35 {
        "rebalance_soft"
    } else {
        "stake_triggered"
    };

    let mut out = BTreeMap::new();
    out.insert("imago_alignment".to_string(), JsonValue::Float(imago_alignment));
    out.insert("imago_drift".to_string(), JsonValue::Float(imago_drift));
    out.insert("stake_usd".to_string(), JsonValue::Float(round4(safe_stake)));
    out.insert("loss_aversion_lambda".to_string(), JsonValue::Float(round4(safe_lambda)));
    out.insert(
        "effective_psychological_stake".to_string(),
        JsonValue::Float(effective_psychological_stake),
    );
    out.insert("at_risk_stake_usd".to_string(), JsonValue::Float(at_risk_stake_usd));
    out.insert(
        "recommended_action".to_string(),
        JsonValue::Str(recommended_action.to_string()),
    );
    out.insert("domain_diffs".to_string(), JsonValue::Array(domain_diffs));
    JsonValue::Object(out)
}

pub fn ok_response(result: JsonValue) -> JsonValue {
    let mut m = BTreeMap::new();
    m.insert("ok".to_string(), JsonValue::Bool(true));
    m.insert("result".to_string(), result);
    JsonValue::Object(m)
}

pub fn err_response(msg: &str) -> JsonValue {
    let mut m = BTreeMap::new();
    m.insert("ok".to_string(), JsonValue::Bool(false));
    m.insert("error".to_string(), JsonValue::Str(msg.to_string()));
    JsonValue::Object(m)
}

pub fn dispatch_request(req: &JsonValue) -> JsonValue {
    let Some(map) = req.as_object() else {
        return err_response("Request must be a JSON object");
    };
    let op = map.get("op").and_then(|v| v.as_str()).unwrap_or("");
    let payload = map.get("payload").and_then(|v| v.as_object());

    match op {
        "ping" => {
            let mut res = BTreeMap::new();
            res.insert("worker".to_string(), JsonValue::Str("habitops-diff-worker".to_string()));
            res.insert("version".to_string(), JsonValue::Str(env!("CARGO_PKG_VERSION").to_string()));
            res.insert("forbid_unsafe".to_string(), JsonValue::Bool(true));
            ok_response(JsonValue::Object(res))
        }
        "compute_habit_diff" => {
            let target = payload
                .and_then(|p| p.get("target_spec"))
                .and_then(|v| v.as_array())
                .unwrap_or(&[]);
            let actual = payload
                .and_then(|p| p.get("actual_log"))
                .and_then(|v| v.as_array())
                .unwrap_or(&[]);
            ok_response(compute_habit_diff(target, actual))
        }
        "score_higuchi_fractal" => {
            let empty = BTreeMap::new();
            let series = payload
                .and_then(|p| p.get("series_by_domain"))
                .and_then(|v| v.as_object())
                .unwrap_or(&empty);
            let k_max = payload
                .and_then(|p| p.get("k_max"))
                .and_then(|v| v.as_i64())
                .unwrap_or(4)
                .clamp(2, 16) as usize;
            ok_response(score_higuchi_fractal(series, k_max))
        }
        "audit_imago_alignment" => {
            let declared = payload
                .and_then(|p| p.get("declared_values"))
                .and_then(|v| v.as_array())
                .unwrap_or(&[]);
            let actual = payload
                .and_then(|p| p.get("actual_time"))
                .and_then(|v| v.as_array())
                .unwrap_or(&[]);
            let stake = payload
                .and_then(|p| p.get("stake_usd"))
                .and_then(|v| v.as_f64())
                .unwrap_or(50.0);
            let lambda = payload
                .and_then(|p| p.get("loss_aversion_lambda"))
                .and_then(|v| v.as_f64())
                .unwrap_or(2.25);
            ok_response(audit_imago_alignment(declared, actual, stake, lambda))
        }
        _ => err_response(&format!("Unknown op '{op}'")),
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_habit_diff_shame_free() {
        let mut t = BTreeMap::new();
        t.insert("habit".to_string(), JsonValue::Str("deep_work".to_string()));
        t.insert("target_count".to_string(), JsonValue::Int(2));
        t.insert("min_minutes".to_string(), JsonValue::Int(90));
        t.insert("domain".to_string(), JsonValue::Str("craft".to_string()));

        let mut a = BTreeMap::new();
        a.insert("habit".to_string(), JsonValue::Str("deep_work".to_string()));
        a.insert("count".to_string(), JsonValue::Int(1));
        a.insert("minutes".to_string(), JsonValue::Int(45));

        let res = compute_habit_diff(&[JsonValue::Object(t)], &[JsonValue::Object(a)]);
        let obj = res.as_object().unwrap();
        assert_eq!(obj["shame_free"], JsonValue::Bool(true));
        assert_eq!(
            obj["plan_summary"].as_object().unwrap()["needs_patch"].as_i64(),
            Some(1)
        );
    }

    #[test]
    fn test_higuchi_and_imago() {
        let mut series = BTreeMap::new();
        series.insert(
            "focus".to_string(),
            JsonValue::Array(vec![
                JsonValue::Float(1.0),
                JsonValue::Float(2.0),
                JsonValue::Float(3.0),
                JsonValue::Float(4.0),
                JsonValue::Float(5.0),
                JsonValue::Float(6.0),
            ]),
        );
        let h = score_higuchi_fractal(&series, 3);
        assert_eq!(h.as_object().unwrap()["domain_count"].as_i64(), Some(1));

        let mut d = BTreeMap::new();
        d.insert("domain".to_string(), JsonValue::Str("craft".to_string()));
        d.insert("target_share".to_string(), JsonValue::Float(1.0));
        let mut a = BTreeMap::new();
        a.insert("domain".to_string(), JsonValue::Str("craft".to_string()));
        a.insert("hours".to_string(), JsonValue::Float(10.0));
        let im = audit_imago_alignment(&[JsonValue::Object(d)], &[JsonValue::Object(a)], 50.0, 2.25);
        assert_eq!(im.as_object().unwrap()["recommended_action"].as_str(), Some("aligned"));
    }
}
