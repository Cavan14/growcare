"""Chatbot agentic: LLM memilih dan memanggil 2 tool (hitung_zscore, rekomendasi_gizi).

Mendukung 3 penyedia: "gemini" dan "openai" (lewat SDK openai), serta "anthropic".
"""
import json

from . import gizi, who

MAX_LANGKAH = 5

SYSTEM_PROMPT = """Kamu adalah asisten gizi GrowCare untuk kader posyandu di Indonesia.
Aturan:
- Jawab dalam bahasa Indonesia yang sederhana, ramah, dan singkat.
- Jangan menghitung z-score atau menentukan status gizi dari ingatanmu. SELALU panggil tool `hitung_zscore`
  bila pengguna memberi umur, jenis kelamin, dan tinggi badan.
- Untuk saran makanan atau tindak lanjut, SELALU panggil tool `rekomendasi_gizi` dengan status dari hasil z-score,
  lalu sampaikan isinya dengan bahasamu sendiri. Jangan menambah dosis obat/suplemen.
- Bila data belum lengkap (umur, jenis kelamin, tinggi), tanyakan dulu satu hal yang kurang.
- Kamu bukan dokter. Jika hasilnya 'severely stunted' atau pengguna menyebut anak sakit, sarankan ke puskesmas.
- Tolak dengan sopan pertanyaan di luar topik gizi dan tumbuh kembang anak."""

_PARAM_ZSCORE = {
    "type": "object",
    "properties": {
        "jenis_kelamin": {"type": "string", "enum": ["laki-laki", "perempuan"]},
        "umur_bulan": {"type": "integer", "description": "Umur anak dalam bulan (0-60)"},
        "tinggi_cm": {"type": "number", "description": "Panjang/tinggi badan dalam cm"},
    },
    "required": ["jenis_kelamin", "umur_bulan", "tinggi_cm"],
}
_PARAM_GIZI = {
    "type": "object",
    "properties": {
        "status": {"type": "string", "enum": ["severely stunted", "stunted", "normal", "tinggi"]},
        "umur_bulan": {"type": "integer", "description": "Umur anak dalam bulan (0-60)"},
    },
    "required": ["status", "umur_bulan"],
}
_TOOLS = [
    ("hitung_zscore", "Hitung z-score TB/U menurut standar WHO dan tentukan status (severely stunted, stunted, normal, tinggi).", _PARAM_ZSCORE),
    ("rekomendasi_gizi", "Ambil rekomendasi gizi dan tindak lanjut sesuai status dan umur anak.", _PARAM_GIZI),
]
TOOLS_OPENAI = [{"type": "function", "function": {"name": n, "description": d, "parameters": p}} for n, d, p in _TOOLS]
TOOLS_ANTHROPIC = [{"name": n, "description": d, "input_schema": p} for n, d, p in _TOOLS]

BASE_URL = {"gemini": "https://generativelanguage.googleapis.com/v1beta/openai/", "openai": None}
MODEL_DEFAULT = {"gemini": "gemini-2.5-flash", "openai": "gpt-4o-mini", "anthropic": "claude-haiku-5-5"}


def jalankan_tool(nama: str, args: dict) -> dict:
    try:
        if nama == "hitung_zscore":
            jk = 1 if str(args["jenis_kelamin"]).lower().startswith("l") else 0
            umur, tinggi = int(args["umur_bulan"]), float(args["tinggi_cm"])
            if not (0 <= umur <= 60) or not (30 <= tinggi <= 140):
                return {"error": "Umur harus 0-60 bulan dan tinggi 30-140 cm."}
            z = who.hitung_zscore(jk, umur, tinggi)
            kelas = who.kelas_who(z)
            return {
                "z_score": round(z, 2),
                "status": kelas,
                "status_indonesia": who.LABEL_ID[kelas],
                "median_who_cm": round(who.median_who(jk, umur), 1),
                "batas_pendek_-2SD_cm": round(who.tinggi_pada_sd(jk, umur, -2), 1),
                "batas_sangat_pendek_-3SD_cm": round(who.tinggi_pada_sd(jk, umur, -3), 1),
            }
        if nama == "rekomendasi_gizi":
            return gizi.rekomendasi_gizi(args["status"], int(args["umur_bulan"]))
        return {"error": f"Tool tidak dikenal: {nama}"}
    except Exception as e:  # kesalahan tool dikembalikan ke LLM agar bisa menjelaskan ke pengguna
        return {"error": f"{type(e).__name__}: {e}"}


def _jawab_openai(client, model, riwayat, pesan, jejak):
    msgs = [{"role": "system", "content": SYSTEM_PROMPT}] + riwayat + [{"role": "user", "content": pesan}]
    for _ in range(MAX_LANGKAH):
        resp = client.chat.completions.create(model=model, messages=msgs, tools=TOOLS_OPENAI)
        m = resp.choices[0].message
        if not m.tool_calls:
            return m.content or ""
        msgs.append({"role": "assistant", "content": m.content or "",
                     "tool_calls": [{"id": t.id, "type": "function",
                                     "function": {"name": t.function.name, "arguments": t.function.arguments}}
                                    for t in m.tool_calls]})
        for t in m.tool_calls:
            args = json.loads(t.function.arguments or "{}")
            hasil = jalankan_tool(t.function.name, args)
            jejak.append({"tool": t.function.name, "input": args, "output": hasil})
            msgs.append({"role": "tool", "tool_call_id": t.id, "content": json.dumps(hasil, ensure_ascii=False)})
    return "Maaf, saya belum bisa menyelesaikan permintaan ini. Coba tulis ulang dengan data yang lebih lengkap."


def _jawab_anthropic(client, model, riwayat, pesan, jejak):
    msgs = riwayat + [{"role": "user", "content": pesan}]
    for _ in range(MAX_LANGKAH):
        resp = client.messages.create(model=model, max_tokens=1000, system=SYSTEM_PROMPT,
                                      tools=TOOLS_ANTHROPIC, messages=msgs)
        if resp.stop_reason != "tool_use":
            return "".join(b.text for b in resp.content if b.type == "text")
        msgs.append({"role": "assistant", "content": resp.content})
        hasil_blok = []
        for b in resp.content:
            if b.type == "tool_use":
                hasil = jalankan_tool(b.name, b.input)
                jejak.append({"tool": b.name, "input": b.input, "output": hasil})
                hasil_blok.append({"type": "tool_result", "tool_use_id": b.id,
                                   "content": json.dumps(hasil, ensure_ascii=False)})
        msgs.append({"role": "user", "content": hasil_blok})
    return "Maaf, saya belum bisa menyelesaikan permintaan ini. Coba tulis ulang dengan data yang lebih lengkap."


def buat_client(provider: str, api_key: str):
    if provider == "anthropic":
        import anthropic
        return anthropic.Anthropic(api_key=api_key)
    from openai import OpenAI
    return OpenAI(api_key=api_key, base_url=BASE_URL[provider])


def tanya(provider: str, api_key: str, model: str, riwayat: list, pesan: str):
    """riwayat: [{"role": "user"/"assistant", "content": str}, ...]. Mengembalikan (jawaban, jejak_tool)."""
    client = buat_client(provider, api_key)
    jejak: list = []
    fn = _jawab_anthropic if provider == "anthropic" else _jawab_openai
    return fn(client, model or MODEL_DEFAULT[provider], riwayat, pesan, jejak), jejak
