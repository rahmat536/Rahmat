#!/usr/bin/env python3
"""build_audio.py — The Wealth Desk Ep. 04
Generates:
  1. Per-chapter neural TTS (en-US-BrianMultilingualNeural, calm measured stealth-wealth narrator)
  2. Exact word-level & sentence-level timestamps -> exact chapter timings JSON
  3. Bespoke 100% fresh warm piano / soft ambient pulse music bed (Dm7-Fmaj7-Am7-Cmaj7, 68 BPM)
  4. Real-world subtle foley SFX (glass clink, paper thud, keyboard click, phone chime, rain bed, sigh/latch)
  5. Sidechain-ducked mix (-20 dB music under voice) mastered to -14 LUFS via ffmpeg loudnorm
  6. captions_ep04.srt (exact YouTube captions) + captions_ep04.ass (centered uppercase bold white/#fbbf24 burned-in)
"""
import asyncio
import json
import math
import os
import re
import subprocess
from pathlib import Path

import edge_tts
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

ROOT = Path("/home/antigravity/yt_wealth_desk_ep04")
AUDIO_DIR = ROOT / "assets" / "audio"
MUSIC_DIR = ROOT / "assets" / "music"
SFX_DIR = ROOT / "assets" / "sfx"
AUDIO_DIR.mkdir(parents=True, exist_ok=True)
MUSIC_DIR.mkdir(parents=True, exist_ok=True)
SFX_DIR.mkdir(parents=True, exist_ok=True)

VOICE = "en-US-BrianMultilingualNeural"
RATE = "-4%"
PITCH = "-2Hz"
SR = 48000

# 16 tight cinematic chapters (~3,200 words total -> ~21.5 min @ ~148 WPM!)
CHAPTERS = [
    {
        "id": "ch01",
        "title": "Friday, 7:40 PM",
        "plate_seq": ["steakhouse", "steakhouse_derek_cu", "phone_reveal"],
        "text": """It's Friday night, seven-forty P.M. The steakhouse smells like charred butter, cedar, and somebody else's bonus check.

Across the white tablecloth, Derek—sales director, crisp charcoal blazer, silver chronograph—drops the black leather check folder between us. Right beside it sits the heavy key fob to his leased BMW. Eleven hundred and eighty dollars a month. Before insurance.

The check is one thousand, one hundred and forty dollars. Split five ways, that's two hundred and twenty-eight dollars a head. You ordered a wedge salad, grilled salmon, and ice water. Fifty-six dollars total.

Derek lifts his third Scotch, taps the glass against the salt shaker until the booth quiets down, and grins straight at you.

"Easy, everybody," he says loud enough for the next table to turn. "Split it four ways instead. Marcus still drives a twelve-year-old Honda with paint peeling off the trunk. Dude probably parks two blocks down so the valet doesn't call a tow truck."

Two coworkers chuckle into their napkins. Nobody looks you in the eye.

Your face doesn't move. Your pulse stays flat. You don't argue. You don't flex. You set your water glass down softly and give him three quiet words.

"Split it evenly."

Because if they could see the dark phone screen resting face down against your jeans right now, the whole booth would stop chewing. Four quiet accounts sit inside it. Your 401(k): seven hundred and ninety-eight thousand, thirty-two dollars. Your Roth IRA: two hundred and forty-eight thousand, eight hundred and six dollars. Your Health Savings Account: one hundred and thirty-four thousand, nine hundred and twenty-five dollars. Your taxable brokerage: two hundred and fifty-five thousand, four hundred and seven dollars.

Total net worth: one million, four hundred and thirty-seven thousand, one hundred and seventy dollars. Just over one point four four million. At forty years old.

No inheritance. No crypto gamble. No lucky stock pick. Just automatic index investing and a lifestyle creep firewall locked in sixteen years ago. And by the end of tonight, when the valet pulls two cars up to the curb, Derek is going to feel something quiet—without you ever raising your voice once."""
    },
    {
        "id": "ch02",
        "title": "May 2010",
        "plate_seq": ["apartment_2010", "cubicle_2010"],
        "text": """To understand how you pay a two-hundred-and-twenty-eight-dollar tab without blinking, rewind sixteen years.

May 2010. You're twenty-four.

Your first full-time job title is IT Support Specialist. You reset forgotten passwords, swap dead power supplies, and crawl under beige cubicles untangling network cables. Starting salary: forty-four thousand dollars a year. After taxes and basic health insurance, roughly two thousand, eight hundred and fifty dollars lands in checking each month.

Your apartment sits above a dry cleaner that hums at six every morning. Rent is seven hundred and forty dollars. You own a thrift-store couch, a twenty-dollar drip coffee maker, and a used beige sedan whose driver's window squeaks whenever it rains.

Around the office, everyone spends their first paycheck like it has an expiration date. One guy finances a lifted truck at six hundred dollars a month before probation ends. Another upgrades to a downtown loft eating forty-five percent of her take-home pay.

You feel the pull, too. Nobody is immune to wanting to look grown up.

Then one Tuesday evening, your dad—a retired mail carrier who wore the same winter coat for nine winters—writes one line on a diner napkin.

"Decide who gets paid first when the direct deposit hits. If the dealership gets paid first, you work for the car. If your future self gets paid first, the car stops mattering."

That napkin stays in your desk drawer."""
    },
    {
        "id": "ch03",
        "title": "The One Checkbox",
        "plate_seq": ["hr_checkbox", "paycheck_split"],
        "text": """Week two on the job, HR emails the 401(k) enrollment link. Most new hires say they'll set it up once they catch up on rent, then forget for three years.

You open it on Friday morning.

The company match is clean: one hundred percent on your first four percent, plus fifty percent on the next two. Put in six percent, and they hand you five percent free. That's an instant eighty-three percent return before the stock market even opens Monday morning.

At forty-four thousand dollars, six percent is two thousand, six hundred and forty dollars a year—about two hundred and twenty a month pre-tax. Because it lowers taxable income, your paycheck only feels roughly a hundred and eighty dollars lighter. Meanwhile your employer adds another two thousand, two hundred dollars every year for free.

Then you spot a tiny gray checkbox at the bottom: Automatic Annual Increase.

You check it. Two percent higher every January, synced to raises. You put one hundred percent into a low-cost S&P 500 index fund charging zero point zero three percent—just three dollars a year per ten thousand invested.

Four minutes total.

By December 2010, your 401(k) holds five thousand, one hundred and seventy-seven dollars. A tiny starter Roth IRA adds one thousand, two hundred and eighty-four. Net worth: six thousand, four hundred and sixty dollars. Nobody claps. Nobody notices. That's the point."""
    },
    {
        "id": "ch04",
        "title": "The Empty Driveway",
        "plate_seq": ["honda_rule_card", "cash_transfer_card"],
        "text": """Fast forward to 2014. You're twenty-eight, promoted to Systems Administrator at sixty-three thousand dollars a year.

Your old beige sedan finally throws a transmission code worth more than the car. Everybody in the office parking lot offers the exact same advice: "You're making sixty-three grand now. Go lease a nice Audi. Look the part."

Instead, on a quiet Saturday morning, you meet a retiring teacher named Ray and buy his clean silver 2014 Honda Civic with forty-two thousand miles. You pay cash from the sinking fund you've fed since 2011. No loan. No lienholder. Just a blue paper title folded inside a Manila envelope.

That afternoon, you invent the rule that defines the next twelve years: the No Car Payment Rule.

Every month normal drivers send a check to a lender for a depreciating bumper, you send a fake car payment directly into your taxable brokerage account.

You start modest in 2014: three hundred dollars a month. Every single year your salary climbs, that auto-transfer climbs by another hundred—four hundred, five hundred, six hundred, all the way up to fourteen hundred dollars a month by 2026.

Meanwhile your coworkers trade up every thirty-six months. New leather smell. New grille. Same zero balance waiting at the end of every lease."""
    },
    {
        "id": "ch05",
        "title": "Two Tax Buckets",
        "plate_seq": ["tax_jars", "hsa_vault_card"],
        "text": """While that fake car payment feeds your brokerage account, you unlock two quieter levers most Americans barely touch.

First: the Roth IRA. Dollars go in after tax, which feels painless at twenty-five—and every dividend and decade of compounding grows completely tax-free forever. In 2010 through 2012, you put in what you could: twelve hundred, twenty-four hundred, thirty-six hundred. From 2013 onward, you max the IRS limit every single year—five thousand, five hundred in 2013, six thousand in 2019, six thousand, five hundred in 2023, seven thousand in 2024 and 2025, and seven thousand, five hundred in 2026.

Second: the Health Savings Account—the only triple-tax-advantaged vault in the U.S. tax code. Tax-deductible going in. Tax-free compounding inside. Tax-free coming out for qualified medical costs.

When your employer launches an HSA plan in 2012 with five hundred dollars a year in free seed money, most coworkers spend it on contact lenses or leave it earning zero point one percent cash interest.

You pay routine doctor bills out of checking, save the scanned receipts, and invest every HSA dollar in an S&P 500 index fund. Crucially, the five-hundred-dollar employer seed counts toward the IRS self-only cap—three thousand, one hundred in 2012 up to four thousand, four hundred in 2026—so you adjust payroll deductions cleanly by five hundred to never over-contribute a penny.

By forty, that overlooked folder holds one hundred and thirty-four thousand, nine hundred and twenty-five dollars."""
    },
    {
        "id": "ch06",
        "title": "The First $100K",
        "plate_seq": ["first_100k_card", "tax_jars"],
        "text": """Charlie Munger once warned that the first hundred thousand dollars is the hardest thing you'll ever build. After that, the engine starts pulling harder than your paycheck.

For five years, it feels painfully slow.

2010 ends at six thousand, four hundred and sixty dollars.
2011 crawls to fifteen thousand, one hundred and eighty-six—the market barely moves two percent.
2012 reaches thirty-one thousand, nine hundred and six.
2013 jumps to sixty-two thousand, one hundred and eighty-seven.
2014 lands at ninety-five thousand, nine hundred and eighty-two dollars.

Four thousand and eighteen dollars short of six figures. You close the laptop and go to sleep.

Then comes 2015. The market finishes almost completely flat—just one point three percent. No hype. No headline rally. Just steady automated paychecks buying shares every two weeks.

On a quiet Thursday night in February 2015, you log in and see six digits for the very first time. By December 2015, at age twenty-nine, you finish at one hundred and twenty-five thousand, three hundred and eighty-nine dollars.

No screenshot. No celebration post. Just a warm mug of tea and your silver Honda under the streetlamp outside. Money stopped being an emergency. It became an engine."""
    },
    {
        "id": "ch07",
        "title": "The Quiet Years",
        "plate_seq": ["quiet_years_chart", "apartment_2010"],
        "text": """What happens between 2015 and 2019 never goes viral. That's why most people quit.

It's the boring middle.

Promotions arrive steadily: sixty-eight thousand in 2015, seventy-four in 2016, eighty as Senior Systems Admin in 2017, eighty-six in 2018, ninety-two in 2019. Every single time HR hands you a raise letter, you trigger your Lifestyle Creep Firewall: at least half of every net raise routes straight to investments before your checking account ever learns the new number exists.

You stay in a clean, quiet apartment with morning sun. You pack lunch three or four days a week—skipping twenty-dollar weekday bowls that quietly drain five thousand dollars a year. You keep phones for four years.

Watch the quiet snowball roll behind the curtain:
2016 closes at one hundred and seventy-three thousand, two hundred and sixty-eight dollars.
2017 closes at two hundred and forty-eight thousand, three hundred and six.
2018 drops minus four point four percent—anchors scream recession on TV—yet your automated buying scoops discounted shares, so you still finish higher at two hundred and seventy-six thousand, two hundred and seventeen.
Then 2019 surges twenty-seven point seven percent, and your balance jumps to four hundred and one thousand, four hundred and seventy-three dollars.

Four years after crossing a hundred grand, you're sitting on four hundred thousand—and nobody around you has a clue."""
    },
    {
        "id": "ch08",
        "title": "The $575 Lesson",
        "plate_seq": ["mistake_fee_card", "hr_checkbox"],
        "text": """This path wasn't spotless. You made one real mistake—and it cost real dollars.

Early in 2014, before you truly read fee tables, you walked into your bank branch with ten thousand dollars of extra savings. A smiling advisor slid a glossy brochure across the desk recommending an actively managed mutual fund with smooth mountain charts.

"Just sign line four," he said.

You skipped page twelve of the prospectus. Line four carried a five point seven five percent front-end sales load and a one point one five percent annual expense ratio.

The moment your check cleared, five hundred and seventy-five dollars vanished straight into commissions. Before the market moved a penny, you were down to nine thousand, four hundred and twenty-five dollars.

Three years later, in 2017, you finally read the fee disclosure PDF on a rainy Sunday. Compared to a zero point zero three percent S&P 500 index fund, you'd already burned one thousand and ninety-eight dollars and thirty-one cents. You sold it that afternoon and moved every remaining penny into the low-cost index.

Compounded forward to 2026, that single glossy brochure cost you three thousand, six hundred and seven dollars—and left alone all thirteen years, it would have drained seven thousand, two hundred and sixty-four dollars.

One rule went into your phone notes forever: never buy a fund whose fee you can't explain in ten seconds."""
    },
    {
        "id": "ch09",
        "title": "March 2020",
        "plate_seq": ["march_2020_card", "apartment_2010"],
        "text": """Then came the real test. March 2020. Age thirty-four.

In thirty-three brutal days, the S&P 500 plunges thirty-four percent. You started 2020 at four hundred and one thousand, four hundred and seventy-three dollars. At the bottom, your screen glows red: two hundred and sixty-four thousand, nine hundred and seventy-two dollars.

One hundred and thirty-six thousand, five hundred and one dollars—more than an entire year's pay—gone on paper in five weeks.

That same gray Wednesday, your manager drops a fifteen-minute Zoom invite on your calendar titled Department Restructuring.

Your stomach tightens. The panic whisper sounds completely rational: hit Sell right now, protect what's left until things calm down.

Two boring systems saved your entire decade. First, a fully funded high-yield cash emergency buffer meant you didn't need to sell one single share to pay rent. Your team survived the restructuring with a salary freeze at ninety-four thousand.

Second, you closed the brokerage app. You eased extra brokerage transfers down slightly—from eight hundred to six hundred a month just to pad cash—but you never stopped buying. Every Friday, payroll scooped index shares thirty percent off.

By December 2020, the market rallied fifteen point two percent on the year. You didn't just win back the hundred and thirty-six grand. You crossed half a million for the first time: five hundred and eight thousand and forty-five dollars."""
    },
    {
        "id": "ch10",
        "title": "The Showroom Temptation",
        "plate_seq": ["honda_rule_card", "steakhouse_derek_cu"],
        "text": """2021 was the year everyone felt invincible.

Your balance surged twenty-five point seven percent, leaping to six hundred and eighty-nine thousand, three hundred and seventy-four dollars. Coworkers traded crypto screenshots in the break room and swapped paid-off cars for seventy-thousand-dollar SUVs.

One October Saturday, even you wandered into a dealership just to look.

A salesman placed a key fob in your palm. Heated leather. Panoramic roof. Digital dashboard wider than your first apartment TV.

"One thousand and eighty-five a month," he smiled, tapping a four-square sheet. "You work in tech. You've earned it."

You sat inside for sixty seconds. It smelled spotless. For half a heartbeat, you imagined never hearing the faint whistle in your Honda's window seal again.

Then the quiet math ran automatically. Thirteen thousand dollars a year flowing out of your future for a heated steering wheel—instead of buying back whole years of your own calendar.

You handed the fob back, walked across the asphalt to your seven-year-old silver Civic, and turned the key. It started on the first crank. It always does."""
    },
    {
        "id": "ch11",
        "title": "The 2022 Drop",
        "plate_seq": ["march_2020_card", "quiet_years_chart"],
        "text": """If you expect straight lines up, 2022 humbles you fast.

Inflation spiked. Interest rates jumped. Equities dropped eighteen point one percent across the year.

Your portfolio slid from six hundred and eighty-nine thousand, three hundred and seventy-four dollars down to six hundred and seven thousand, seven hundred and fifty-three. Even after pouring fresh cash from your new Cloud Infrastructure salary of one hundred and six thousand dollars, you still ended the year eighty-one thousand dollars lower than you started it.

That's where most savers break. They stare at twelve months of sacrifice and whisper, "Why am I driving a nine-year-old Honda just to lose eighty grand?"

You didn't break. You understood the quiet secret: down years aren't lost wealth unless you hit Sell. They're just discounted shares stacking quietly in the dark.

You maxed your 401(k) cap of twenty thousand, five hundred. Maxed your six-thousand-dollar Roth IRA. Maxed your three-thousand-six-fifty HSA. Sent one thousand dollars every single month into brokerage."""
    },
    {
        "id": "ch12",
        "title": "The Numbers Turn",
        "plate_seq": ["compounding_curve_card", "phone_reveal"],
        "text": """Then compounding reveals its real geometry.

2023: Salary one hundred and twelve thousand. Market rebounds twenty-three point two percent. Your net worth surges nearly two hundred grand in one year—to eight hundred and six thousand, five hundred and ninety-six dollars.

2024: Salary one hundred and eighteen thousand. Market climbs twenty-two point four percent. On a quiet Tuesday evening, your balance crosses a line you never once pictured on an IT paycheck: one million dollars. You finish 2024 at one million, forty-seven thousand, five hundred and fifty-five dollars. For the first time, your money earned more in twelve months than you did working two thousand hours behind a keyboard.

2025: Salary one hundred and twenty-three thousand. Market rises thirteen point four percent. Net worth reaches one million, two hundred and forty-eight thousand, six hundred and ninety-seven dollars.

2026: Age forty. Salary one hundred and twenty-eight thousand—cleanly below the one-hundred-fifty-three-thousand single Roth IRA phase-out, so every tax-advantaged bucket stays wide open. Market finishes up ten point one percent.

Your exact verified ledger:
401(k): seven hundred and ninety-eight thousand, thirty-two dollars.
Roth IRA: two hundred and forty-eight thousand, eight hundred and six.
HSA: one hundred and thirty-four thousand, nine hundred and twenty-five.
Brokerage: two hundred and fifty-five thousand, four hundred and seven.
Total: one million, four hundred and thirty-seven thousand, one hundred and seventy dollars.

Look under the hood: you put in five hundred and twenty-five thousand, forty dollars. Employers gifted seventy-nine thousand, seven hundred. The market built eight hundred and thirty-two thousand, four hundred and thirty dollars—fifty-seven point nine percent of your wealth."""
    },
    {
        "id": "ch13",
        "title": "Derek's Lease Math",
        "plate_seq": ["bmw_vs_honda_card", "steakhouse_derek_cu"],
        "text": """Now park your twelve-year-old Honda right beside Derek's leased BMW.

Derek isn't evil. He's just playing a loud game where the scoreboard hangs on the bumper instead of the balance sheet.

Since 2014—the exact twelve years you kept that silver Civic—Derek leased four new BMWs back-to-back. Average payment: eleven hundred and eighty dollars a month.

Multiply eleven hundred and eighty by one hundred and forty-four months: one hundred and sixty-nine thousand, nine hundred and twenty dollars in pure cash. Gone forever. Zero equity. Zero title. At lease end, he owes another down payment just to keep standing still.

Now run the quiet alternate universe where that exact payment stayed invested:
Over those same twelve years at seven percent, it equals two hundred and sixty-six thousand, six hundred and eighty-seven dollars.
At ten percent over twelve years: three hundred and twenty-eight thousand, nine hundred and fifteen dollars.
Stretched twenty years at eight percent: six hundred and ninety-nine thousand, six hundred and seventy-eight dollars.
Stretched thirty years at eight percent: one million, seven hundred and seventy thousand, three hundred and forty-eight dollars.

One badge on a steering wheel—repeated for a career—costs a full retirement."""
    },
    {
        "id": "ch14",
        "title": "Back at the Table",
        "plate_seq": ["steakhouse", "valet_climax_card"],
        "text": """Which brings us back to Friday night. Eight twenty-five P.M.

The loud laugh around the booth has faded into tired clinking silverware. You pull a plain matte card from your pocket, slide it calmly into the leather check folder—two hundred and twenty-eight dollars plus your own generous tip. Zero smirk. Zero lecture.

Twenty minutes later, the group steps beneath the glowing neon canopy into cool damp night air.

The valet glides up first in Derek's glossy black BMW. Derek grabs the heavy fob—and pauses for one tiny second as a red alert lights up his phone screen: BMW Financial Services, auto-draft scheduled, one thousand, one hundred and eighty dollars.

A minute later, your twelve-year-old silver Honda Civic rolls softly to the curb. Faint scuff on the rear bumper. Slightly foggy left headlight. Paid off since the afternoon you shook Ray's hand in 2014.

Derek leans against his black door frame, trying one last joke to break the quiet.

"Man, someday you gotta treat yourself," he says. "What are you even saving for?"

You open the Honda door, meet his eyes with complete calm—no smugness, no bitterness—and give him three quiet words.

"My own time."

You tip the valet ten dollars cash and ease out into the quiet dark street. Behind you, the steakhouse neon shrinks smaller in the mirror—along with every voice that ever priced a person by their car payment."""
    },
    {
        "id": "ch15",
        "title": "The Quiet Math",
        "plate_seq": ["quiet_math_summary_card", "tax_jars"],
        "text": """Before the screen fades, here is every verified assumption and rule in plain sight:

Timeline: seventeen tax years, 2010 through 2026, ages twenty-four to forty.
Salary: started at forty-four thousand in IT Support, climbed steadily to one hundred and twenty-eight thousand in Cloud Infrastructure—always below the Roth IRA single phase-out.
Core rules, one hundred percent IRS-compliant every single year:
401(k) auto-escalation from six percent up to the IRS cap—twenty-four thousand, five hundred in 2026—capturing a five percent employer match.
Roth IRA maxed every year from 2013 onward—seven thousand, five hundred in 2026.
Invested HSA treated as a retirement vault—four thousand, four hundred self-only cap in 2026, including the five-hundred-dollar employer seed.
No Car Payment Rule feeding brokerage from three hundred a month in 2014 up to fourteen hundred a month in 2026.
Return assumption: historical-calibrated blended S&P 500 nominal series averaging twelve point three percent annualized net of zero point zero three percent fees across the 2010 to 2026 cycle, including negative years 2018 and 2022. Conservative long-term planning uses roughly seven percent real, inflation-adjusted returns.
Verified total: one million, four hundred and thirty-seven thousand, one hundred and seventy dollars."""
    },
    {
        "id": "ch16",
        "title": "The Kitchen Lamp",
        "plate_seq": ["final_kitchen_card"],
        "text": """You pull into your quiet driveway at nine-oh-five P.M. The little four-cylinder engine ticks gently as it cools.

Inside the kitchen, you flip on one warm amber lamp above the counter. You hang the worn silver Honda key on its brass hook beside the door. You rinse your stainless thermos, set it upside down to dry for Monday morning, and rest both palms on the wooden counter.

Nobody at that steakhouse knows what sits quietly behind your name. You don't need them to.

Because real wealth doesn't roar from a valet lane. It doesn't flash from a wrist or beg for applause over a split check.

Real wealth sounds like a quiet kitchen lamp, a car that owes nobody a dime, and Monday morning belonging to you if you ever decide it should.

If you want to keep building quietly, subscribe to The Wealth Desk. Would you have shown Derek the balance just once—or kept it silent forever? Tell us in the comments."""
    },
]

def total_words():
    return sum(len(c["text"].split()) for c in CHAPTERS)

async def synth_chapter(ch):
    out_mp3 = AUDIO_DIR / f"{ch['id']}.mp3"
    out_meta = AUDIO_DIR / f"{ch['id']}_words.json"
    if out_mp3.exists() and out_meta.exists() and out_mp3.stat().st_size > 10000 and out_meta.stat().st_size > 1000:
        meta = json.loads(out_meta.read_text())
        print(f"  [{ch['id']}] CACHED -> {meta['duration']:6.2f}s ({len(meta['words'])} wb)", flush=True)
        return meta["duration"]
    comm = edge_tts.Communicate(ch["text"], VOICE, rate=RATE, pitch=PITCH, boundary="WordBoundary")
    words = []
    with open(out_mp3, "wb") as f:
        async for chunk in comm.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                words.append({
                    "offset": chunk["offset"] / 1e7,
                    "duration": chunk["duration"] / 1e7,
                    "text": chunk["text"],
                })
    dur = float(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(out_mp3)
    ]).decode().strip())
    out_meta.write_text(json.dumps({"id": ch["id"], "title": ch["title"], "duration": dur, "words": words}))
    print(f"  [{ch['id']}] {ch['title']:24s} -> {dur:6.2f}s ({len(ch['text'].split()):3d} words, {len(words)} wb)", flush=True)
    return dur

def build_piano_bed(total_sec: float, out_wav: Path):
    """100% fresh bespoke warm felt-piano + soft sub-pad ambient score (Dm9 -> Fmaj7 -> Am9 -> Cmaj7, 68 BPM)."""
    rng = np.random.default_rng(20260104)
    n = int(total_sec * SR)
    y = np.zeros((n, 2), dtype=np.float32)

    # Chord progression in Hz (warm intimate voicing)
    chords = [
        [146.83, 220.00, 261.63, 329.63, 349.23],  # Dm9
        [174.61, 220.00, 261.63, 329.63],           # Fmaj7
        [110.00, 196.00, 246.88, 261.63, 329.63],  # Am9
        [130.81, 196.00, 246.88, 329.63],           # Cmaj7
    ]
    bar_sec = (4 * 60.0) / 68.0  # ~3.53s per chord bar
    num_bars = int(math.ceil(total_sec / bar_sec)) + 1

    # Soft felt piano note envelope helper
    def add_note(buf, start_s, freq, dur_s, amp, pan=0.0):
        i0 = max(0, int(start_s * SR))
        m = int(dur_s * SR)
        if i0 >= n or m <= 0:
            return
        m = min(m, n - i0)
        t = np.arange(m, dtype=np.float32) / SR
        # Warm fundamental + subtle 2nd/3rd harmonics (felt hammer mellow tone)
        wave = (np.sin(2 * np.pi * freq * t)
                + 0.22 * np.sin(2 * np.pi * freq * 2.0 * t) * np.exp(-t * 1.9)
                + 0.06 * np.sin(2 * np.pi * freq * 3.0 * t) * np.exp(-t * 3.2))
        attack = np.minimum(t / 0.035, 1.0)
        decay = np.exp(-t * (1.15 if freq < 200 else 1.55))
        sig = (wave * attack * decay * amp).astype(np.float32)
        gL = math.sqrt(0.5 * (1.0 - pan))
        gR = math.sqrt(0.5 * (1.0 + pan))
        buf[i0:i0+m, 0] += sig * gL
        buf[i0:i0+m, 1] += sig * gR

    for b in range(num_bars):
        t0 = b * bar_sec
        ch = chords[b % len(chords)]
        # Sustained warm bass pad root
        add_note(y, t0, ch[0] * 0.5, bar_sec * 1.18, 0.14, pan=-0.1)
        # Gentle arpeggiated felt-piano pattern (varies subtly every 4 bars)
        order = [0, 1, 2, 3] if (b // 4) % 2 == 0 else [0, 2, 1, 3]
        for k, idx in enumerate(order):
            note_f = ch[min(idx, len(ch) - 1)]
            add_note(y, t0 + k * (bar_sec / 4.0) + rng.uniform(-0.015, 0.015),
                     note_f, bar_sec * 0.95, 0.11 if k == 0 else 0.075,
                     pan=-0.35 + 0.22 * k)
        # Occasional delicate high melody bell every 2 bars
        if b % 2 == 1:
            add_note(y, t0 + bar_sec * 0.5, ch[-1] * 2.0, bar_sec * 0.85, 0.045, pan=0.32)

    # Very subtle warm rain texture in background (bandpass filtered pink-ish noise)
    rain = rng.standard_normal(n).astype(np.float32)
    sos = butter(3, [400, 3200], btype="bandpass", fs=SR, output="sos")
    rain = sosfilt(sos, rain).astype(np.float32)
    rain *= 0.018 / (np.std(rain) + 1e-6)
    y[:, 0] += rain
    y[:, 1] += np.roll(rain, 137)

    # Low-pass master mellow warmth
    sos_lp = butter(2, 4200, btype="lowpass", fs=SR, output="sos")
    y[:, 0] = sosfilt(sos_lp, y[:, 0])
    y[:, 1] = sosfilt(sos_lp, y[:, 1])

    # Gentle fade in & fade out
    fi = min(int(2.5 * SR), n)
    fo = min(int(4.0 * SR), n)
    y[:fi] *= np.linspace(0, 1, fi, dtype=np.float32)[:, None]
    y[-fo:] *= np.linspace(1, 0, fo, dtype=np.float32)[:, None]

    # Normalize bed peak safely
    peak = float(np.max(np.abs(y))) + 1e-6
    y = y * (0.72 / peak)
    sf.write(str(out_wav), y, SR, subtype="PCM_16")
    print(f"Built bespoke music bed: {out_wav} ({total_sec:.1f}s)")

def build_sfx():
    """Synthesize subtle real-world foley cues (glass clink, folder thud, phone buzz, click, chime, door latch)."""
    rng = np.random.default_rng(740)
    def save(name, arr):
        arr = arr.astype(np.float32)
        arr /= (np.max(np.abs(arr)) + 1e-6)
        sf.write(str(SFX_DIR / f"{name}.wav"), arr * 0.65, SR, subtype="PCM_16")

    # 1. Glass clink (steakhouse)
    t = np.arange(int(0.45 * SR)) / SR
    clink = (np.sin(2*np.pi*3180*t)*np.exp(-t*18) + 0.6*np.sin(2*np.pi*4720*t)*np.exp(-t*24) + 0.35*np.sin(2*np.pi*6190*t)*np.exp(-t*32))
    save("glass_clink", clink)

    # 2. Check folder leather thud
    t = np.arange(int(0.28 * SR)) / SR
    thud = np.sin(2*np.pi*92*t*np.exp(-t*6))*np.exp(-t*16) + 0.3*rng.standard_normal(len(t))*np.exp(-t*45)
    save("folder_thud", thud)

    # 3. Soft keyboard/checkbox click
    t = np.arange(int(0.12 * SR)) / SR
    click = np.sin(2*np.pi*1650*t)*np.exp(-t*90) + 0.4*rng.standard_normal(len(t))*np.exp(-t*140)
    save("checkbox_click", click)

    # 4. Warm emerald milestone chime
    t = np.arange(int(1.2 * SR)) / SR
    chime = (np.sin(2*np.pi*523.25*t) + 0.5*np.sin(2*np.pi*783.99*t) + 0.3*np.sin(2*np.pi*1046.5*t)) * np.minimum(t/0.015, 1.0) * np.exp(-t*2.8)
    save("milestone_chime", chime)

    # 5. Subtle phone buzz
    t = np.arange(int(0.38 * SR)) / SR
    buzz = (np.sin(2*np.pi*148*t) + 0.4*np.sin(2*np.pi*296*t)) * (np.sin(2*np.pi*22*t) > 0) * np.exp(-t*3.0)
    save("phone_buzz", buzz)

    # 6. Soft switch/lamp click
    t = np.arange(int(0.15 * SR)) / SR
    sw = np.sin(2*np.pi*920*t)*np.exp(-t*80) + 0.5*np.sin(2*np.pi*2400*t)*np.exp(-t*120)
    save("lamp_click", sw)
    print("Built 6 real-world foley SFX.")

def fmt_srt_time(s: float) -> str:
    h = int(s // 3600)
    m = int((s % 3600) // 60)
    sec = int(s % 60)
    ms = int(round((s - int(s)) * 1000))
    if ms == 1000:
        sec += 1; ms = 0
    return f"{h:02d}:{m:02d}:{sec:02d},{ms:03d}"

def fmt_ass_time(s: float) -> str:
    h = int(s // 3600)
    m = int((s % 3600) // 60)
    sec = int(s % 60)
    cs = int(round((s - int(s)) * 100))
    if cs == 100:
        sec += 1; cs = 0
    return f"{h}:{m:02d}:{sec:02d}.{cs:02d}"

HIGHLIGHT_WORDS = {
    "MILLION", "THOUSAND", "HUNDRED", "DOLLARS", "DOLLAR", "PERCENT", "MATCH",
    "FREE", "TAX-FREE", "FOREVER", "HONDA", "BMW", "ROTH", "HSA", "401(K)",
    "CHECKBOX", "RULE", "QUIET", "TIME", "EVENLY", "FIREWALL", "COMPOUNDING",
    "SELL", "BUYING", "NEVER", "OWN", "ZERO", "CASH", "LEASE", "FEES",
}

def is_highlight(w: str) -> bool:
    clean = re.sub(r"[^A-Z0-9\$\-\(\)\.%]", "", w.upper())
    return any(ch.isdigit() for ch in clean) or clean.startswith("$") or clean in HIGHLIGHT_WORDS

def write_captions(all_words, out_srt: Path, out_ass: Path):
    # Chunk into crisp readable 5-7 word lines (great for mobile & centered bottom safe zone)
    chunks = []
    cur = []
    for w in all_words:
        cur.append(w)
        ends_sent = w["text"].endswith((".", "?", "!", ":", ";"))
        if len(cur) >= 7 or (ends_sent and len(cur) >= 3):
            chunks.append(cur)
            cur = []
    if cur:
        chunks.append(cur)

    srt_lines = []
    ass_events = []
    for idx, ch in enumerate(chunks, 1):
        t0 = ch[0]["t0"]
        t1 = max(ch[-1]["t1"], t0 + 0.55)
        txt = " ".join(x["text"] for x in ch)
        srt_lines.append(f"{idx}\n{fmt_srt_time(t0)} --> {fmt_srt_time(t1)}\n{txt}\n")

        # ASS word-colored uppercase line (white default, #fbbf24 yellow -> ASS &H0024BFFB& BGR!)
        styled = []
        for x in ch:
            up = x["text"].upper().replace("{", "").replace("}", "")
            if is_highlight(x["text"]):
                styled.append(r"{\c&H0024BFFB&}" + up + r"{\c&H00FFFFFF&}")
            else:
                styled.append(up)
        line_ass = " ".join(styled)
        ass_events.append(f"Dialogue: 0,{fmt_ass_time(t0)},{fmt_ass_time(t1)},Main,,0,0,0,,{line_ass}")

    out_srt.write_text("\n".join(srt_lines))
    ass_header = """[Script Info]
Title: The Wealth Desk Ep 04
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 720
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Main,Noto Sans,34,&H00FFFFFF,&H0024BFFB,&H00000000,&H99000000,1,0,0,0,100,100,0.8,0,1,3.2,2.0,2,70,70,30,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    out_ass.write_text(ass_header + "\n".join(ass_events) + "\n")
    print(f"Wrote {len(chunks)} caption blocks -> {out_srt.name} & {out_ass.name}")

async def main():
    print(f"Total spoken words: {total_words()} (target ~3,100-3,400 words)", flush=True)
    # Synthesize any remaining chapters concurrently
    await asyncio.gather(*(synth_chapter(ch) for ch in CHAPTERS))

    # Concatenate chapters with natural calm 0.75s chapter pauses & build global timeline
    pause_sec = 0.75
    timeline = []
    all_words = []
    concat_parts = []
    cursor = 0.35  # brief opening breath

    # Opening silence
    open_wav = AUDIO_DIR / "sil_open.wav"
    sf.write(str(open_wav), np.zeros((int(0.35 * SR), 1), dtype=np.float32), SR, subtype="PCM_16")
    gap_wav = AUDIO_DIR / "sil_gap.wav"
    sf.write(str(gap_wav), np.zeros((int(pause_sec * SR), 1), dtype=np.float32), SR, subtype="PCM_16")
    tail_wav = AUDIO_DIR / "sil_tail.wav"
    sf.write(str(tail_wav), np.zeros((int(2.2 * SR), 1), dtype=np.float32), SR, subtype="PCM_16")

    concat_list = AUDIO_DIR / "concat.txt"
    lines = [f"file '{open_wav}'"]

    for i, ch in enumerate(CHAPTERS):
        meta = json.loads((AUDIO_DIR / f"{ch['id']}_words.json").read_text())
        wav_path = AUDIO_DIR / f"{ch['id']}.wav"
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error", "-i", str(AUDIO_DIR / f"{ch['id']}.mp3"),
            "-ar", str(SR), "-ac", "1", str(wav_path)
        ], check=True)
        dur = float(subprocess.check_output([
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", str(wav_path)
        ]).decode().strip())
        timeline.append({
            "id": ch["id"],
            "title": ch["title"],
            "start": round(cursor, 3),
            "end": round(cursor + dur, 3),
            "duration": round(dur, 3),
            "plate_seq": ch["plate_seq"],
        })
        for w in meta["words"]:
            all_words.append({
                "t0": cursor + w["offset"],
                "t1": cursor + w["offset"] + w["duration"],
                "text": w["text"],
            })
        lines.append(f"file '{wav_path}'")
        cursor += dur
        if i < len(CHAPTERS) - 1:
            lines.append(f"file '{gap_wav}'")
            cursor += pause_sec

    lines.append(f"file '{tail_wav}'")
    cursor += 2.2
    concat_list.write_text("\n".join(lines) + "\n")

    voice_wav = AUDIO_DIR / "voice_full.wav"
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
        "-i", str(concat_list), "-c", "copy", str(voice_wav)
    ], check=True)

    # Save exact timeline
    (ROOT / "timeline.json").write_text(json.dumps({"total_duration": round(cursor, 3), "chapters": timeline}, indent=2))
    print(f"Total audio duration: {cursor:.2f}s ({cursor/60:.2f} min)")

    # Write exact captions (.srt + .ass)
    write_captions(all_words, ROOT / "captions_ep04.srt", ROOT / "captions_ep04.ass")

    # Build bespoke music bed & foley SFX
    music_wav = MUSIC_DIR / "piano_bed_dm.wav"
    build_piano_bed(cursor + 1.0, music_wav)
    build_sfx()

    # Mix voice + sidechain-ducked piano bed + timed foley SFX -> master -14 LUFS!
    # Load voice + music cleanly in numpy for exact ducking & zero clipping!
    v_data, _ = sf.read(str(voice_wav), dtype="float32")
    if v_data.ndim > 1:
        v_data = v_data[:, 0]
    m_data, _ = sf.read(str(music_wav), dtype="float32")
    n = len(v_data)
    m_data = m_data[:n]
    if len(m_data) < n:
        m_data = np.pad(m_data, ((0, n - len(m_data)), (0, 0)))

    # Smooth RMS envelope for ducking music (-19 dB during speech, -12 dB during pauses)
    win = int(0.35 * SR)
    sq = v_data ** 2
    kernel = np.ones(win, dtype=np.float32) / win
    rms = np.sqrt(np.convolve(sq, kernel, mode="same") + 1e-8)
    speech_mask = np.clip((rms - 0.015) / 0.06, 0.0, 1.0)
    music_gain = 0.20 * (1.0 - speech_mask) + 0.085 * speech_mask
    mix = np.stack([v_data * 0.92, v_data * 0.92], axis=1) + m_data * music_gain[:, None]

    # Place subtle real-world foley SFX anchored to chapter starts
    sfx_map = [
        (timeline[0]["start"] + 4.8, "folder_thud", 0.18),
        (timeline[0]["start"] + 21.5, "glass_clink", 0.20),
        (timeline[0]["start"] + 42.0, "phone_buzz", 0.15),
        (timeline[2]["start"] + 18.0, "checkbox_click", 0.18),
        (timeline[5]["start"] + 38.0, "milestone_chime", 0.16),
        (timeline[11]["start"] + 24.0, "milestone_chime", 0.17),
        (timeline[13]["start"] + 24.0, "phone_buzz", 0.15),
        (timeline[15]["start"] + 8.0, "lamp_click", 0.20),
    ]
    for ts, sname, gain in sfx_map:
        s_arr, _ = sf.read(str(SFX_DIR / f"{sname}.wav"), dtype="float32")
        i0 = int(ts * SR)
        m = min(len(s_arr), n - i0)
        if i0 >= 0 and m > 0:
            mix[i0:i0+m, 0] += s_arr[:m] * gain
            mix[i0:i0+m, 1] += s_arr[:m] * gain

    pre_wav = AUDIO_DIR / "mix_pre_norm.wav"
    sf.write(str(pre_wav), np.clip(mix, -0.99, 0.99), SR, subtype="PCM_16")

    master_wav = AUDIO_DIR / "master_14lufs.wav"
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-i", str(pre_wav),
        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
        "-ar", str(SR), "-ac", "2", str(master_wav)
    ], check=True)
    # Clean large intermediate WAVs? Keep pre_norm until verified
    print(f"Mastered -14 LUFS audio -> {master_wav}")

    # Verify LUFS quickly
    res = subprocess.run([
        "ffmpeg", "-hide_banner", "-i", str(master_wav),
        "-af", "ebur128=framelog=verbose", "-f", "null", "-"
    ], capture_output=True, text=True)
    for ln in res.stderr.splitlines()[-12:]:
        if "I:" in ln or "Peak:" in ln or "LRA:" in ln:
            print(" ", ln.strip())

if __name__ == "__main__":
    asyncio.run(main())
