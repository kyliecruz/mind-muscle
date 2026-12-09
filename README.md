# Mind Muscle: how to run it

Mind Muscle turns any topic into a lesson you can **Read & See** (text, picture, animated demo, diagram), **Listen** to, or **Do** (hands-on activity, drag-and-drop games, quiz).
It uses a model running in **LM Studio** on your own laptop. The lesson itself never leaves your computer. The only internet use is fetching a picture from Wikipedia (it just hides if you're offline) and the optional YouTube / Khan Academy links.

---

## Step 1: Set up LM Studio (one time)

1. Open **LM Studio** (the regular app, not Bionic).
2. Load a chat model. Good choices:
   - 16 GB RAM: **Gemma 4 12B** (Q4)
   - 32 GB RAM or more: **Qwen 3.6 27B** (Q4)
   - 8 GB RAM: any 4B instruct model
3. In the model's load settings, set **Context Length to 8192** or more.
4. Go to the **Developer** tab and switch the server to **Running**. It should say port **1234**.
5. If the model has a **Thinking / Reasoning** toggle, turn it **off**. It's much faster.

## Step 2: Start Mind Muscle

**Windows:** double-click `start-windows.bat`
**Mac:** open Terminal in this folder and run `python3 server.py`

Your browser opens **http://localhost:8000** automatically. Keep the black window open while you use the app.

> Don't have Python? Install it from python.org (on Windows, tick "Add Python to PATH").
> No time for that? Open `index.html` directly in Chrome, and in LM Studio's server settings turn on **Enable CORS**.

## Step 3: Use it

1. Check the top box shows a **green dot: Connected**.
2. Pick your model in the **Model** list (the one marked ✅ loaded).
3. Type a topic, choose a level, and pick a depth:
   - **Quick**: about a 2-minute read, fastest
   - **Standard**: about a 5-minute read
   - **Deep dive**: about a 10-minute read with "Real-world connections" and "Common mistakes" sections and 5 quiz questions. Takes the AI a few minutes. Set the model's **Context Length to 16384** for this.
4. Click **Make my lesson**. You'll see a live counter, so you know it's working.

**Math and science topics** (fractions, equations, Pythagorean theorem, velocity…) automatically get **worked examples with real equations**, step by step, and calculation questions in the quiz.

---

## If something goes wrong

| What you see | Fix |
|---|---|
| Red dot: **Can't reach LM Studio** | LM Studio's server isn't Running, or it's on a different port. Turn it on, then click **Check again**. |
| **Server is on, but no model is loaded** | Load a model in LM Studio, then **Check again**. |
| **Couldn't make a lesson** | Click **Make my lesson** again. If it repeats, turn off thinking or try a different model. Open "What the AI sent back" to see why. |
| **Model ran out of room** | Turn off thinking/reasoning for that model, or raise its context length. |
| Very slow | Use a smaller model, close other apps, and make sure Bionic isn't working on something at the same time. |

## Presentation-day checklist

- [ ] LM Studio open, model loaded, server Running, **before** class
- [ ] Generate one lesson at home first so the model is warmed up
- [ ] Close Bionic (or leave it idle) during the demo
- [ ] Backup 1: the **Photosynthesis** and **Adding fractions** sample buttons work with no model at all
- [ ] Backup 2: a screen recording of a full run

## How it works (for your slides)

- `index.html`: the whole app (page, styles and code in one file). No internet libraries needed.
- `server.py`: a tiny local web server. It serves the page and forwards AI requests to LM Studio, so the browser never blocks them.
- **Picture:** the AI suggests a Wikipedia article name; the app shows that article's main image with a credit link. (Local text models can't draw pictures, so this is the honest way to get a real one.)
- **Do tab games:** "Put the steps in order" (drag cards or use the arrows) and "Match the words" (drag words onto meanings, or tap a word then tap its box). Works with a mouse, a touchscreen or the keyboard.
- **Quiz safety net:** if a model sends options as just "A, B, C, D", the app finds the real answers in the question text, or skips that question instead of showing a broken one.
- **Demo:** an animated, narrated walkthrough built from the lesson's steps, made right in the browser. The YouTube button finds real videos.
- The app asks the model for the lesson in a strict JSON format (LM Studio "structured output"). If a model doesn't support that, it falls back to plain mode, cleans up the reply (removes code fences, thinking text, stray commas) and retries once more.
- Ratings and time spent per tab are saved only in your browser. The app opens your most-used format first.
- Every lesson shows a reminder that AI can make mistakes, plus a button to see the raw AI reply.
