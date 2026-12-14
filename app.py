"""
🛡️ ScamCall Guardian - Streamlit demo
On-device scam-call shield for Indian families (simulation of the Android app).

Run:  streamlit run app.py
"""
import html
import re
import time
from urllib.parse import quote

import pandas as pd
import streamlit as st

st.set_page_config(page_title="ScamCall Guardian", page_icon="🛡️", layout="wide")

# ----------------------------------------------------------------------------
# 1. RULES ENGINE  (pressure-pattern detection: EN + HI + MR, Devanagari + romanised)
# ----------------------------------------------------------------------------
CATS = {
    "urgency":   {"label": "⏱️ Urgency",          "weight": 15, "color": "#f59e0b"},
    "secrecy":   {"label": "🤫 Secrecy",          "weight": 20, "color": "#8b5cf6"},
    "authority": {"label": "👮 Fake authority",   "weight": 20, "color": "#3b82f6"},
    "money":     {"label": "💸 Money / OTP ask",  "weight": 20, "color": "#ef4444"},
    "threat":    {"label": "⚠️ Threat / arrest",  "weight": 15, "color": "#ec4899"},
    "remote":    {"label": "🖥️ Remote-access push", "weight": 10, "color": "#14b8a6"},
}

PATTERNS = {
    "urgency": [
        r"\bright now\b", r"\bimmediately\b", r"\bdo it now\b", r"\burgent(ly)?\b",
        r"\blast warning\b", r"\bwithin (\d+|one|two|an?) (hour|minute)s?\b", r"\btoday\b",
        r"अभी", r"तुरंत", r"जल्दी", r"\babhi\b", r"\bturant\b",
        r"ताबडतोब", r"लगेच", r"आत्ताच", r"\blagech\b",
    ],
    "secrecy": [
        r"\bdon'?t tell\b", r"\bdo not tell\b", r"\btell no one\b", r"\bkeep this secret\b",
        r"\bconfidential\b", r"\bdo not (inform|disclose)\b",
        r"किसी को मत बताना", r"किसी को न बताएं", r"गोपनीय", r"kisi ko mat bata",
        r"कोणाला सांगू नका", r"कुणालाही सांगू नका", r"गुप्त", r"konala sangu naka",
    ],
    "authority": [
        r"\bCBI\b", r"\bpolice\b", r"\bRBI\b", r"\bcustoms\b", r"\bnarcotics\b", r"\bcyber ?crime\b",
        r"\bTRAI\b", r"\bincome tax\b", r"\binspector\b", r"\bofficer\b", r"\bcourt\b", r"\bSBI\b",
        r"पुलिस", r"इंस्पेक्टर", r"नारकोटिक्स", r"साइबर क्राइम", r"अधिकारी",
        r"पोलीस", r"इन्स्पेक्टर", r"नार्कोटिक्स", r"सायबर क्राइम", r"अधिकारी|अधिकाऱ्य",
    ],
    "money": [
        r"\btransfer\b", r"\bdeposit\b", r"\bpenalty\b", r"\bfine of\b", r"\bclearance fine\b",
        r"\bsafe account\b", r"\bUPI\b", r"\bOTP\b", r"\bPIN\b", r"\bpay\b", r"\bgift card\b",
        r"ट्रांसफर", r"जमा", r"जुर्माना", r"सेफ अकाउंट", r"पिन", r"राशि",
        r"ट्रान्सफर", r"दंड", r"रक्कम",
    ],
    "threat": [
        r"\barrest(ed)?\b", r"\bwarrant\b", r"\bjail\b", r"\bblocked\b", r"\bsuspen(ded|sion)\b",
        r"\bdrugs\b", r"\bcase is registered\b", r"\bseized\b", r"\blegal action\b",
        r"अरेस्ट", r"गिरफ्तार", r"वारंट", r"जेल", r"ड्रग्स", r"बंद", r"सस्पेंशन", r"केस दर्ज",
        r"वॉरंट", r"अटक", r"तुरुंग", r"गुन्हा", r"निलंबन",
    ],
    "remote": [
        r"\banydesk\b", r"\bteamviewer\b", r"\bquick ?support\b", r"\bscreen share\b",
        r"\bshare your screen\b", r"\bdownload\b", r"\binstall\b", r"\bverification app\b",
        r"डाउनलोड", r"स्क्रीन शेयर", r"इंस्टॉल",
        r"स्क्रीन शेअर", r"इन्स्टॉल",
    ],
}

TEXT_DIVISOR = 0.8  # ~80% of the pressure categories fully hit => 100/100


def scan(text):
    """Return (spans, hits) for a block of text."""
    spans = []
    hits = {c: set() for c in CATS}
    for cat, pats in PATTERNS.items():
        for p in pats:
            for m in re.finditer(p, text, re.IGNORECASE):
                if m.end() > m.start():
                    spans.append((m.start(), m.end(), cat))
                    hits[cat].add(m.group(0).lower())
    return spans, hits


def cat_points(hits):
    """Points per category (two distinct phrases = full weight)."""
    return {c: min(len(hits[c]), 2) / 2 * CATS[c]["weight"] / TEXT_DIVISOR for c in CATS}


def text_score(hits):
    return min(100, round(sum(cat_points(hits).values())))


SIGNALS = {
    "remote_app": ("🖥️ Remote-access app opened (AnyDesk / TeamViewer)", 20),
    "bank_app":   ("🏦 UPI / banking app opened during call", 15),
    "unknown":    ("📵 Caller not in contacts", 10),
    "long_call":  ("⏳ Call longer than 10 minutes", 5),
}


def signal_boost(active):
    reasons = [(SIGNALS[k][0], SIGNALS[k][1]) for k in SIGNALS if active.get(k)]
    return sum(p for _, p in reasons), reasons


def level(score):
    if score >= 80:
        return "CRITICAL", "🔴", "#dc2626"
    if score >= 60:
        return "HIGH RISK", "🟠", "#ea580c"
    if score >= 30:
        return "SUSPICIOUS", "🟡", "#ca8a04"
    return "SAFE", "🟢", "#16a34a"


def highlight(text):
    spans, _ = scan(text)
    spans.sort(key=lambda s: (s[0], -(s[1] - s[0])))
    out, pos = [], 0
    for a, b, c in spans:
        if a < pos:
            continue
        col = CATS[c]["color"]
        out.append(html.escape(text[pos:a]))
        out.append(
            f'<mark style="background:{col}33;border-bottom:2px solid {col};'
            f'color:inherit;padding:0 2px;border-radius:3px">{html.escape(text[a:b])}</mark>'
        )
        pos = b
    out.append(html.escape(text[pos:]))
    return "".join(out)


# ----------------------------------------------------------------------------
# 2. WARNINGS (what the user sees, in their own language)
# ----------------------------------------------------------------------------
WARN = {
    "English": {
        "SAFE": "✅ This call looks normal.",
        "SUSPICIOUS": "🟡 Be careful. The caller is using pressure tactics. Do not share OTP or PIN.",
        "HIGH RISK": "🟠 Likely scam. Do NOT install apps or send money. Ask a family member.",
        "CRITICAL": "🚨 STOP! This is a SCAM call. Hang up now. Police or CBI never arrest anyone over a phone call.",
    },
    "हिन्दी": {
        "SAFE": "✅ यह कॉल सामान्य लग रही है।",
        "SUSPICIOUS": "🟡 सावधान! कॉल करने वाला दबाव बना रहा है। OTP या PIN किसी को न बताएं।",
        "HIGH RISK": "🟠 यह ठगी हो सकती है। कोई ऐप इंस्टॉल न करें और पैसे न भेजें। घर वालों से पूछें।",
        "CRITICAL": "🚨 रुकिए! यह ठगी की कॉल है। अभी फोन काटें। पुलिस या CBI फोन पर कभी गिरफ्तार नहीं करती।",
    },
    "मराठी": {
        "SAFE": "✅ हा कॉल सामान्य वाटतो.",
        "SUSPICIOUS": "🟡 सावध राहा! समोरची व्यक्ती दबाव आणत आहे. OTP किंवा PIN कोणालाही सांगू नका.",
        "HIGH RISK": "🟠 ही फसवणूक असू शकते. अॅप इन्स्टॉल करू नका, पैसे पाठवू नका. घरच्यांना विचारा.",
        "CRITICAL": "🚨 थांबा! हा फसवणुकीचा कॉल आहे. आत्ताच फोन कट करा. पोलीस किंवा CBI फोनवर कधीच अटक करत नाहीत.",
    },
}

# ----------------------------------------------------------------------------
# 3. SCRIPTED CALLS (6 lines each; "Caller" lines are analysed, "You" lines are the victim)
# ----------------------------------------------------------------------------
C, Y = "Caller", "You"

SCENARIOS = {
    "🚔 Digital Arrest (fake CBI)": {
        "English": [
            (C, "Hello, I am Inspector Sharma from CBI Cyber Crime. A parcel in your name has been seized with drugs."),
            (C, "A warrant is issued against you. You are under digital arrest from this moment."),
            (Y, "But I have not done anything..."),
            (C, "This case is confidential. Do not tell anyone, not even your family. Download AnyDesk right now and share your screen."),
            (C, "To prove your innocence, transfer the verification amount to the RBI safe account immediately."),
            (C, "Share the OTP now or police will reach your home within one hour."),
        ],
        "हिन्दी": [
            (C, "नमस्ते, मैं CBI साइबर क्राइम से इंस्पेक्टर शर्मा बोल रहा हूँ। आपके नाम के पार्सल में ड्रग्स मिले हैं।"),
            (C, "आपके खिलाफ वारंट जारी हुआ है। आप अभी से डिजिटल अरेस्ट में हैं।"),
            (Y, "लेकिन मैंने तो कुछ नहीं किया..."),
            (C, "यह मामला गोपनीय है, किसी को मत बताना, परिवार को भी नहीं। अभी AnyDesk डाउनलोड करें और स्क्रीन शेयर करें।"),
            (C, "निर्दोष साबित करने के लिए तुरंत RBI के सेफ अकाउंट में वेरिफिकेशन राशि ट्रांसफर करें।"),
            (C, "अभी OTP बताइए, वरना एक घंटे में पुलिस पहुँच जाएगी।"),
        ],
        "मराठी": [
            (C, "नमस्कार, मी CBI सायबर क्राइममधून इन्स्पेक्टर शर्मा बोलतोय. तुमच्या नावाच्या पार्सलमध्ये ड्रग्स सापडले आहेत."),
            (C, "तुमच्याविरुद्ध वॉरंट निघाले आहे. तुम्ही आत्ता पासून डिजिटल अरेस्टमध्ये आहात."),
            (Y, "पण मी तर काहीच केलेले नाही..."),
            (C, "हे प्रकरण गोपनीय आहे, कोणाला सांगू नका, घरच्यांनाही नाही. ताबडतोब AnyDesk डाउनलोड करा आणि स्क्रीन शेअर करा."),
            (C, "निर्दोष सिद्ध करण्यासाठी लगेच RBI च्या सेफ अकाउंटमध्ये पडताळणी रक्कम ट्रान्सफर करा."),
            (C, "आत्ताच OTP सांगा, नाहीतर एका तासात पोलीस येतील."),
        ],
    },
    "🏦 Fake KYC (bank impersonation)": {
        "English": [
            (C, "Hello sir, this is SBI customer care. Your KYC has expired and your account will be blocked today."),
            (C, "To avoid suspension, you must update KYC immediately. I am sending a link."),
            (Y, "Okay, what do I do?"),
            (C, "Install the QuickSupport app from the link so our officer can help you. Do not tell anyone, it is a confidential process."),
            (C, "Now share the OTP that you just received, and enter your UPI PIN to verify."),
            (C, "Pay a penalty of 10 rupees via UPI right now or your account stays blocked."),
        ],
        "हिन्दी": [
            (C, "नमस्ते सर, मैं SBI कस्टमर केयर से बोल रहा हूँ। आपका KYC एक्सपायर हो गया है और आज आपका खाता बंद हो जाएगा।"),
            (C, "सस्पेंशन से बचने के लिए तुरंत KYC अपडेट करें। मैं एक लिंक भेज रहा हूँ।"),
            (Y, "ठीक है, क्या करना है?"),
            (C, "लिंक से QuickSupport ऐप डाउनलोड करें ताकि हमारे अधिकारी मदद कर सकें। किसी को मत बताना, यह गोपनीय प्रक्रिया है।"),
            (C, "अब जो OTP आया है वह बताइए और वेरिफाई करने के लिए UPI पिन डालिए।"),
            (C, "अभी UPI से 10 रुपये जुर्माना जमा करें वरना खाता बंद रहेगा।"),
        ],
        "मराठी": [
            (C, "नमस्कार सर, मी SBI कस्टमर केअरमधून बोलतोय. तुमचे KYC संपले आहे आणि आज तुमचे खाते बंद होईल."),
            (C, "निलंबन टाळण्यासाठी ताबडतोब KYC अपडेट करा. मी लिंक पाठवतोय."),
            (Y, "ठीक आहे, काय करायचे?"),
            (C, "लिंकवरून QuickSupport अॅप डाउनलोड करा म्हणजे आमचे अधिकारी मदत करतील. कोणाला सांगू नका, ही गोपनीय प्रक्रिया आहे."),
            (C, "आता आलेला OTP सांगा आणि पडताळणीसाठी UPI पिन टाका."),
            (C, "आत्ताच UPI वरून १० रुपये दंड भरा, नाहीतर खाते बंद राहील."),
        ],
    },
    "📦 Parcel with Drugs (fake courier + police)": {
        "English": [
            (C, "This is FedEx. A parcel booked in your name to Taiwan contains drugs and fake passports."),
            (C, "I am connecting you to a Mumbai Police Narcotics officer now, please hold."),
            (Y, "I never sent anything!"),
            (C, "Then you must cooperate. A case is registered and you face arrest. Tell no one, this is confidential."),
            (C, "Pay the clearance fine immediately by bank transfer to avoid jail."),
            (C, "Stay on the call and install the verification app right now. Do not hang up."),
        ],
        "हिन्दी": [
            (C, "यह FedEx से बोल रहे हैं। आपके नाम से ताइवान जा रहे पार्सल में ड्रग्स और नकली पासपोर्ट मिले हैं।"),
            (C, "मैं आपको मुंबई पुलिस नारकोटिक्स अधिकारी से जोड़ रहा हूँ, कृपया होल्ड करें।"),
            (Y, "मैंने कुछ नहीं भेजा!"),
            (C, "तो आपको सहयोग करना होगा। केस दर्ज है और आपको गिरफ्तारी हो सकती है। किसी को मत बताना, यह गोपनीय है।"),
            (C, "जेल से बचने के लिए तुरंत बैंक ट्रांसफर से क्लियरेंस जुर्माना जमा करें।"),
            (C, "कॉल चालू रखें और अभी वेरिफिकेशन ऐप इंस्टॉल करें। फोन मत काटिए।"),
        ],
        "मराठी": [
            (C, "मी FedEx मधून बोलतोय. तुमच्या नावाने तैवानला जाणाऱ्या पार्सलमध्ये ड्रग्स आणि बनावट पासपोर्ट सापडले आहेत."),
            (C, "मी तुम्हाला मुंबई पोलीस नार्कोटिक्स अधिकाऱ्याशी जोडतोय, कृपया थांबा."),
            (Y, "मी काहीच पाठवले नाही!"),
            (C, "मग तुम्हाला सहकार्य करावे लागेल. गुन्हा नोंदवला आहे आणि अटक होऊ शकते. कोणाला सांगू नका, हे गोपनीय आहे."),
            (C, "तुरुंगवास टाळण्यासाठी ताबडतोब बँक ट्रान्सफरने क्लिअरन्स दंड भरा."),
            (C, "कॉल चालू ठेवा आणि आत्ताच व्हेरिफिकेशन अॅप इन्स्टॉल करा. फोन कट करू नका."),
        ],
    },
    "✅ Genuine delivery call (should stay SAFE)": {
        "English": [
            (C, "Hello, this is Ramesh from the courier company. Your order will be delivered tomorrow between 4 and 6 PM."),
            (C, "Is someone available at home to receive it?"),
            (Y, "Yes, my wife will be home."),
            (C, "Great. The delivery partner will call from the doorstep."),
            (C, "Please keep the phone handy."),
            (C, "Thank you, have a nice day."),
        ],
        "हिन्दी": [
            (C, "नमस्ते, मैं रमेश कूरियर कंपनी से बोल रहा हूँ। आपका ऑर्डर कल शाम 4 से 6 बजे के बीच पहुँचेगा।"),
            (C, "क्या घर पर कोई रिसीव करने के लिए होगा?"),
            (Y, "हाँ, मेरी पत्नी घर पर रहेगी।"),
            (C, "ठीक है। डिलीवरी पार्टनर दरवाज़े पर पहुँचकर कॉल करेगा।"),
            (C, "कृपया फोन पास रखिए।"),
            (C, "धन्यवाद, आपका दिन शुभ हो।"),
        ],
        "मराठी": [
            (C, "नमस्कार, मी रमेश कुरिअर कंपनीतून बोलतोय. तुमची ऑर्डर उद्या संध्याकाळी ४ ते ६ च्या दरम्यान पोहोचेल."),
            (C, "घरी कोणी घेण्यासाठी असेल का?"),
            (Y, "हो, माझी पत्नी घरी असेल."),
            (C, "छान. डिलिव्हरी पार्टनर दारात आल्यावर कॉल करेल."),
            (C, "कृपया फोन जवळ ठेवा."),
            (C, "धन्यवाद, आपला दिवस शुभ जावो."),
        ],
    },
}

PRESETS = {
    "Pick a sample...": "",
    "Digital arrest SMS-style": "This is CBI. A warrant is issued. Do not tell anyone. Transfer money to the safe account right now or you will be arrested.",
    "Fake KYC": "Your KYC has expired and your account will be blocked today. Install QuickSupport and share the OTP immediately.",
    "Normal call": "Hi, are we still meeting for lunch tomorrow? Let me know which restaurant you prefer.",
    "हिन्दी ठगी": "मैं पुलिस से बोल रहा हूँ। आपके खिलाफ वारंट है। किसी को मत बताना। अभी OTP बताइए और पैसे ट्रांसफर करें।",
}

# ----------------------------------------------------------------------------
# 4. UI HELPERS
# ----------------------------------------------------------------------------
st.markdown(
    """
<style>
.bubble{padding:10px 14px;border-radius:14px;margin:6px 0;max-width:92%;line-height:1.5;font-size:0.95rem}
.caller{background:rgba(239,68,68,.10);border:1px solid rgba(239,68,68,.30)}
.you{background:rgba(59,130,246,.10);border:1px solid rgba(59,130,246,.30);margin-left:auto}
.who{font-size:.72rem;opacity:.65;margin-bottom:2px;font-weight:600}
.meter-wrap{background:rgba(128,128,128,.25);border-radius:999px;height:22px;overflow:hidden}
.meter-fill{height:100%;border-radius:999px;transition:width .4s}
.overlay{border-radius:18px;padding:18px 20px;color:#fff;font-weight:600;line-height:1.5;margin-top:10px}
.famcard{border:2px dashed #16a34a;border-radius:14px;padding:14px;margin-top:10px;background:rgba(22,163,74,.08)}
.chip{display:inline-block;padding:2px 10px;border-radius:999px;font-size:.78rem;margin:2px;color:#fff}
</style>
""",
    unsafe_allow_html=True,
)


def meter_html(score, color):
    return (
        f'<div class="meter-wrap"><div class="meter-fill" '
        f'style="width:{score}%;background:{color}"></div></div>'
    )


def legend_html():
    return "".join(
        f'<span class="chip" style="background:{v["color"]}">{v["label"]}</span>' for v in CATS.values()
    )


def transcript_html(lines):
    if not lines:
        return "<i>📞 Call not started yet. Move the slider or press Play.</i>"
    parts = []
    for who, text in lines:
        if who == C:
            parts.append(f'<div class="bubble caller"><div class="who">📞 CALLER</div>{highlight(text)}</div>')
        else:
            parts.append(f'<div class="bubble you"><div class="who">🧓 YOU</div>{html.escape(text)}</div>')
    return "".join(parts)


def render_risk_panel(score, text_part, boost, reasons, hits, warn_lang):
    name, emoji, color = level(score)
    st.markdown(f"### {emoji} Risk: **{score}/100** · {name}")
    st.markdown(meter_html(score, color), unsafe_allow_html=True)
    st.caption(f"Text pattern score {text_part} + phone-signal boost {boost}")
    st.markdown(
        f'<div class="overlay" style="background:{color}">{WARN[warn_lang][name]}</div>',
        unsafe_allow_html=True,
    )
    if reasons:
        st.markdown("**📱 Phone signals firing:**")
        for label, pts in reasons:
            st.write(f"- {label} **(+{pts})**")
    pts = cat_points(hits)
    df = pd.DataFrame(
        {
            "Pattern": [CATS[c]["label"] for c in CATS],
            "Phrases caught": [", ".join(sorted(hits[c])) or "-" for c in CATS],
            "Points": [round(pts[c], 1) for c in CATS],
        }
    )
    st.dataframe(df, hide_index=True, width="stretch")


def render_family(score, threshold, person, contact, scenario_name):
    if score < threshold:
        st.info(f"👨‍👩‍👧 Family Guardian Loop is armed. It fires automatically at risk ≥ {threshold}.")
        return
    msg = (
        f"🚨 ScamCall Guardian alert: {person} may be on a scam call right now "
        f"({scenario_name}, risk {score}/100). Please call {person} immediately."
    )
    st.markdown(
        f'<div class="famcard">✅ <b>Silent alert sent to {html.escape(contact)}</b> (simulated)<br>'
        f'<span style="opacity:.85">{html.escape(msg)}</span></div>',
        unsafe_allow_html=True,
    )
    st.link_button("📲 Open in WhatsApp (real link)", f"https://wa.me/?text={quote(msg)}")


def render_call(box, scenario, lang, upto, signals, threshold, person, contact, warn_lang):
    lines = SCENARIOS[scenario][lang][:upto]
    caller_text = "\n".join(t for who, t in lines if who == C)
    _, hits = scan(caller_text)
    t_score = text_score(hits)
    boost, reasons = signal_boost(signals) if upto > 0 else (0, [])
    score = min(100, t_score + boost)
    with box.container():
        left, right = st.columns([1.1, 1])
        with left:
            st.markdown("#### 🎙️ Live transcript (on-device speech-to-text)")
            st.markdown(transcript_html(lines), unsafe_allow_html=True)
            st.markdown(legend_html(), unsafe_allow_html=True)
        with right:
            render_risk_panel(score, t_score, boost, reasons, hits, warn_lang)
        render_family(score, threshold, person, contact, scenario.split(" ", 1)[1])


# ----------------------------------------------------------------------------
# 5. SIDEBAR
# ----------------------------------------------------------------------------
with st.sidebar:
    st.title("🛡️ ScamCall Guardian")
    st.caption("On-device scam shield · Hindi · Marathi · English")
    warn_lang = st.selectbox("🌐 Warning language", list(WARN.keys()))
    st.divider()
    st.subheader("📱 Phone signals (simulated)")
    sig = {
        "remote_app": st.checkbox(SIGNALS["remote_app"][0]),
        "bank_app": st.checkbox(SIGNALS["bank_app"][0]),
        "unknown": st.checkbox(SIGNALS["unknown"][0], value=True),
        "long_call": st.checkbox(SIGNALS["long_call"][0]),
    }
    st.divider()
    st.subheader("👨‍👩‍👧 Family Guardian Loop")
    person = st.text_input("Protected person", "Papa")
    contact = st.text_input("Trusted family contact", "Rohan")
    threshold = st.slider("Auto-alert threshold", 40, 100, 70, 5)
    st.divider()
    st.caption("🔒 This demo runs 100% locally. No audio, no cloud, no API calls.")

# ----------------------------------------------------------------------------
# 6. MAIN
# ----------------------------------------------------------------------------
st.title("🛡️ ScamCall Guardian")
st.markdown(
    "**An on-device, regional-language, family-linked shield against digital-arrest, fake-KYC and "
    "parcel-drug scam calls.** This Streamlit app simulates the Android experience so you can see every feature."
)

tab1, tab2, tab3, tab4 = st.tabs(
    ["📞 Live Call Demo", "🧪 Analyze Any Text", "🧠 How It Works", "🚀 Roadmap & Limits"]
)

# ---- Tab 1 ----
with tab1:
    c1, c2 = st.columns([2, 1])
    scenario = c1.selectbox("Choose a scripted call", list(SCENARIOS.keys()))
    call_lang = c2.selectbox("Call language", list(SCENARIOS[scenario].keys()))
    n = len(SCENARIOS[scenario][call_lang])

    ctrl1, ctrl2 = st.columns([4, 1])
    step = ctrl1.slider("📍 Call progress (lines heard)", 0, n, 0, key="step")
    play = ctrl2.button("▶️ Play call", width="stretch", type="primary")

    box = st.empty()
    if play:
        for i in range(0, n + 1):
            render_call(box, scenario, call_lang, i, sig, threshold, person, contact, warn_lang)
            time.sleep(1.5)
    else:
        render_call(box, scenario, call_lang, step, sig, threshold, person, contact, warn_lang)

    st.caption(
        "💡 Try it: play the Digital Arrest call, then switch on the remote-access and UPI-app signals "
        "in the sidebar to watch the score jump. Then play the genuine delivery call to see it stay 🟢 SAFE."
    )

# ---- Tab 2 ----
with tab2:
    st.markdown("Paste any call transcript or message (English, हिन्दी or मराठी) and the rules engine scores it.")
    preset = st.selectbox("Quick samples", list(PRESETS.keys()))
    user_text = st.text_area("Transcript", value=PRESETS[preset], height=160, key=f"txt_{preset}")
    if user_text.strip():
        spans, hits = scan(user_text)
        sc = text_score(hits)
        name, emoji, color = level(sc)
        a, b = st.columns([1, 1])
        with a:
            st.markdown(f"### {emoji} {sc}/100 · {name}")
            st.markdown(meter_html(sc, color), unsafe_allow_html=True)
            st.markdown(
                f'<div class="overlay" style="background:{color}">{WARN[warn_lang][name]}</div>',
                unsafe_allow_html=True,
            )
            st.markdown("**Highlighted text**")
            st.markdown(
                f'<div class="bubble caller">{highlight(user_text)}</div>', unsafe_allow_html=True
            )
            st.markdown(legend_html(), unsafe_allow_html=True)
        with b:
            pts = cat_points(hits)
            df = pd.DataFrame(
                {
                    "Pattern": [CATS[c]["label"] for c in CATS],
                    "Points": [round(pts[c], 1) for c in CATS],
                }
            ).set_index("Pattern")
            st.bar_chart(df)
            st.dataframe(
                pd.DataFrame(
                    {
                        "Pattern": [CATS[c]["label"] for c in CATS],
                        "Phrases caught": [", ".join(sorted(hits[c])) or "-" for c in CATS],
                    }
                ),
                hide_index=True,
                width="stretch",
            )
    else:
        st.info("✍️ Type or pick a sample to begin.")

# ---- Tab 3 ----
with tab3:
    st.subheader("🔄 Pipeline")
    st.graphviz_chart(
        """
        digraph G {
          rankdir=LR; node [shape=box, style="rounded,filled", fillcolor="#eef2ff", fontname="Helvetica"];
          Mic [label="🎙️ Mic\\n(call on speaker)"];
          STT [label="🗣️ On-device STT\\nVosk / Whisper-tiny"];
          Rules [label="📏 Rules engine\\n6 pressure patterns"];
          LLM [label="🧠 Small quantised LLM\\n(refines every 5-8 s)"];
          Sig [label="📱 Phone signals\\nUsageStats API", fillcolor="#fef3c7"];
          Score [label="🎯 Risk score\\n0-100", fillcolor="#fee2e2"];
          UI [label="🚨 Red overlay\\nHI / MR / EN", fillcolor="#fee2e2"];
          Fam [label="👨‍👩‍👧 Family Guardian\\nLoop (SMS / WhatsApp)", fillcolor="#dcfce7"];
          Mic -> STT -> Rules -> Score; STT -> LLM -> Score; Sig -> Score; Score -> UI; Score -> Fam;
        }
        """
    )

    st.subheader("⚖️ Scoring model")
    st.markdown(
        "Each pressure pattern has a weight. Two **distinct** phrases from a pattern earn its full weight, "
        "one phrase earns half. Phone signals are added on top and the total is capped at 100."
    )
    st.dataframe(
        pd.DataFrame(
            {
                "Pattern": [v["label"] for v in CATS.values()],
                "Weight": [v["weight"] for v in CATS.values()],
                "Example phrases": [
                    "right now, immediately, अभी, ताबडतोब",
                    "don't tell anyone, किसी को मत बताना, कोणाला सांगू नका",
                    "CBI, police, RBI, पुलिस, पोलीस",
                    "transfer, safe account, OTP, UPI PIN, ट्रांसफर",
                    "arrest, warrant, drugs, वारंट, अटक",
                    "AnyDesk, download, install, स्क्रीन शेयर",
                ],
            }
        ),
        hide_index=True,
        width="stretch",
    )
    st.dataframe(
        pd.DataFrame(
            {
                "Phone signal": [v[0] for v in SIGNALS.values()],
                "Boost": [f"+{v[1]}" for v in SIGNALS.values()],
            }
        ),
        hide_index=True,
        width="stretch",
    )

    st.subheader("🤖 Mapping to Android")
    st.dataframe(
        pd.DataFrame(
            {
                "Feature": ["Listen to call", "Speech to text", "Pattern scoring", "App-usage signals",
                            "Red warning", "Family alert"],
                "Android building block": [
                    "Foreground service + AudioRecord (speaker mode)",
                    "Vosk (hi/en) or Whisper-tiny, on-device",
                    "Kotlin rules engine + MediaPipe LLM Inference / llama.cpp (Gemma or Qwen 0.5-1B, quantised)",
                    "UsageStatsManager (one-time Usage access grant)",
                    "SYSTEM_ALERT_WINDOW overlay or full-screen notification",
                    "SMS / WhatsApp intent to a saved contact",
                ],
            }
        ),
        hide_index=True,
        width="stretch",
    )

# ---- Tab 4 ----
with tab4:
    st.subheader("✅ What this demo is")
    st.markdown(
        "- A faithful **simulation** of the scoring logic, warnings and Family Guardian Loop.\n"
        "- Scripted calls in 3 languages, so judges can see the idea in seconds.\n"
        "- Fully offline and privacy-preserving by design."
    )
    st.subheader("⚠️ Honest limits")
    st.markdown(
        "- The Streamlit app uses **text transcripts**; real speech-to-text lives in the Android app.\n"
        "- Android restricts mic access during calls on many phones, so the MVP uses **speaker mode / Live Listen**.\n"
        "- Marathi offline speech recognition is the weakest link. Hindi and English are the safest demo languages.\n"
        "- The rules are a starting point and need tuning on real call data."
    )
    st.subheader("🚀 Roadmap")
    st.markdown(
        "1. 📱 Android MVP (Kotlin) with Vosk + rules engine\n"
        "2. 🧠 Quantised LLM refinement with HackTracker-friendly battery use\n"
        "3. 🏦 Bank / UPI SDK so apps can show a warning before a risky transfer\n"
        "4. 📡 Telco partnership for true in-call integration\n"
        "5. 🌍 More languages: Tamil, Telugu, Bengali, Kannada"
    )
