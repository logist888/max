"""Шаг 2. Машинный перевод уникальных (язык, фраза) на английский, по убыванию объёма, с возобновлением.
Выход: work/tr/shard_NNNN.tsv (lang, text, english, model). opus-mt для ru/fr/de/it/es/zh/ar, NLLB-600M для остальных."""
import sys, time, os, re
from pathlib import Path
import duckdb, ctranslate2, sentencepiece as spm
from protect import prepare, finalize

M = Path("models"); OUT = Path("work/tr"); OUT.mkdir(parents=True, exist_ok=True)
OPUS = {"ru", "fr", "de", "it", "es", "zh", "ar"}
NLLB = {"ja": "jpn_Jpan", "ko": "kor_Hang", "hi": "hin_Deva", "th": "tha_Thai", "pt": "por_Latn", "nl": "nld_Latn", "tr": "tur_Latn",
        "id": "ind_Latn", "vi": "vie_Latn", "pl": "pol_Latn", "tl": "tgl_Latn", "ms": "zsm_Latn", "sw": "swh_Latn"}
SHARD = 20000; THREADS = int(os.environ.get("THREADS", 4)); PART = int(os.environ.get("PART", 0)); NPART = int(os.environ.get("NPART", 1))
models = {}
def get(lang):
    if lang in models: return models[lang]
    if lang in OPUS:
        d = M / f"opus-{lang}"
        tr = ctranslate2.Translator(str(d), device="cpu", inter_threads=1, intra_threads=THREADS, compute_type="int8")
        sp = spm.SentencePieceProcessor(model_file=str(d / "source.spm")); tg = spm.SentencePieceProcessor(model_file=str(d / "target.spm"))
        models[lang] = ("opus", tr, sp, tg)
    else:
        if "nllb" not in models:
            tr = ctranslate2.Translator(str(M / "nllb"), device="cpu", inter_threads=1, intra_threads=THREADS, compute_type="int8")
            models["nllb"] = ("nllb", tr, spm.SentencePieceProcessor(model_file=str(M / "nllb/sentencepiece.bpe.model")), None)
        models[lang] = models["nllb"]
    return models[lang]

def run(lang, texts, beam):
    kind, tr, sp, tg = get(lang)
    prep = [prepare(lang, x[:200]) for x in texts]
    enc = [sp.encode(p[0], out_type=str) for p in prep]
    order = sorted(range(len(texts)), key=lambda i: len(enc[i])); res = [None] * len(texts)
    for b in range(0, len(order), 128):
        idx = order[b:b + 128]
        if kind == "opus":
            toks = [enc[i][:80] + ["</s>"] for i in idx]
            out = tr.translate_batch(toks, beam_size=beam, max_decoding_length=min(72, max(len(x) for x in toks) * 2 + 8), repetition_penalty=1.1)
            for i, o in zip(idx, out): res[i] = tg.decode(o.hypotheses[0])
        else:
            toks = [[NLLB[lang]] + enc[i][:80] + ["</s>"] for i in idx]
            out = tr.translate_batch(toks, target_prefix=[["eng_Latn"]] * len(toks), beam_size=beam, max_decoding_length=72, repetition_penalty=1.1)
            for i, o in zip(idx, out): res[i] = sp.decode(o.hypotheses[0][1:])
    for i in range(len(res)):
        subs = prep[i][1]
        if subs:
            res[i] = finalize(res[i], subs)
            for ph, en in subs:
                if en not in res[i]: res[i] = (res[i] + " " + en).strip()
    return res

def main():
    c = duckdb.connect()
    rows = c.execute("""select lang, t, max(vol) v from read_parquet('work/phrases.parquet')
      where lang not in ('en','und') and not (lang='ru' and not regexp_matches(t,'[\u0400-\u04FF]')) group by 1,2 order by v desc nulls last, t""").fetchall()
    print("to translate", len(rows), flush=True)
    t0 = time.time(); done = 0
    for s in range(0, len(rows), SHARD):
        f = OUT / f"shard_{s // SHARD:04d}.tsv"
        if (s // SHARD) % NPART != PART: continue
        if f.exists(): done += SHARD; continue
        chunk = rows[s:s + SHARD]; beam = 2 if s < 200000 else 1
        by = {}
        for l, t, v in chunk: by.setdefault(l, []).append(t)
        lines = []
        for l, ts in by.items():
            for t, e in zip(ts, run(l, ts, beam)):
                lines.append(f"{l}\t{t.replace(chr(9),' ')}\t{(e or '').replace(chr(9),' ').replace(chr(10),' ')}\t{'opus' if l in OPUS else 'nllb'}")
        tmp = f.with_suffix(".tmp"); tmp.write_text("\n".join(lines) + "\n", encoding="utf-8"); tmp.replace(f)
        done += len(chunk)
        print(f"{done}/{len(rows)} {done / (time.time() - t0 + 1e-9):.0f}/s", flush=True)
    print("DONE", flush=True)

if __name__ == '__main__':
    main()
