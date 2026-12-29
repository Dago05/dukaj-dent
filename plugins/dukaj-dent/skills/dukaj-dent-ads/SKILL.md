---
name: dukaj-dent-ads
description: Makes Facebook and Instagram ads for the dental clinic Dukaj Dent in Prishtinë, from model ad to finished images. Use for any Dukaj Dent ad, reklama, post or story.
---

# Dukaj Dent ads engine

Reply in the user's language; ad text is in Albanian. Output: ad copy plus images in 1080x1350 and 1080x1920.

## 1. What is known (checked 28 December 2026)
- Dukaj Dent, dental clinic, Mark Dizdari D6/11, Prishtinë. Phone +383 44 107 343. Site dukajdent.com, Instagram @dukajdent, Facebook Dukaj.Dent.
- Dr. Spec. Xhevahire Dukaj, founder, specialist in dental diseases with endodontics.
- Services: check-up, prevention, cleaning, whitening, root canal, prosthetics, orthodontics, oral surgery, implants, children.
- Google: 5.0 from 110 reviews. Check the number again before using it.
- Unconfirmed: hours (site 10:00-20:00, Google 10:00-17:00), and 0% instalments with the ProCredit TOP card (posted September 2026).
- Brand: navy #061537, light aqua #dff1f4, Playfair Display headlines, Maven Pro text. The logo works on navy only.
- Set 1 is done: `copy.md` has the texts, `ready/` the images, `brand/ads.json` the settings. The user approved the style on 28 December 2026.
- Its model ad: Meta Ad Library 943788961916126, Ars Medica Prishtinë, active since 24 March 2026. It opens with fear of the dentist.

## 2. Find a model ad
Open Meta Ad Library in a browser (Claude in Chrome, or the desktop app's built-in browser; plain web fetch does not work):
`https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country=XK&q=KEYWORD&search_type=keyword_unordered&media_type=all`
- Use one specific country code (XK Kosovo, AL Albania, DE Germany). `ALL` returned nothing in tests.
- Search in the local language. Scroll to load the results and sort by "Started running on".
- Useful keywords: dentare, dentist, implante.
- Pick the oldest active dental ad. Months of running is a strong sign, not proof: the library does not show sales. Say so.
- Also look up the client's own ads, so the new ones bring different angles.

Break it down: first line, the single promise, proof, picture, call to action.

## 3. Write four ads
Four different reasons to act, for example fear, a loss avoided, proof, a desire. Each has a headline of 2 to 6 words, body text, a link title and a call to action.
- Use only facts from step 1 or the clinic's own pages. Never invent prices, reviews, results or guarantees.
- Borrow the model's idea, never its text or picture.
- Meta forbids implying that the reader has a condition: not "Do you have diabetes?". Check Meta's current ad standards for health.
- List what the clinic must confirm: claims, reviews and people's photos need consent.

## 4. Make the images
1. Get background photos without text, 4:5, with the object in the lower half and the upper half empty. Use the business's real photos first; otherwise an image generator that is connected, such as Figma `generate_image`. Tell the user that AI photos are AI and that credits were used.
2. Put the photo in `brand/` and add the ad to `brand/ads.json`.
3. Run `python3 scripts/render.py brand`. It writes post and story PNGs to `brand/out/`. It needs Python, Pillow and Chrome or Chromium.
4. Look at every image before delivery: text over objects, line breaks, contrast, logo legibility.

Story images keep text out of the top 250 px and the bottom 380 px, where the app draws its own controls.

## When the user sends a photo or an idea
Look at the photo first, then write the ad from the photo and the idea. Do not ask for a brief; make a first version and offer changes.
- Any size or shape of photo works: use `"layout": "panel"` in `brand/ads.json`. The text sits above the photo. `"edge"` sets how they meet: `"fade"` (default, soft gradient), `"navy"` (fades into navy, white text), `"curve"` or `"card"` (rounded frame). Never a straight hard line across the image: the user rejected it. `"focus": "50% 30%"` moves the crop. Use the normal layout only when the upper half of the photo is empty.
- Convert HEIC photos from an iPhone to JPG first. Warn when a photo is under 1080 px wide or blurred.
- Keep the real photo as it is: never retouch teeth, faces or treatment results.
- Patient photos, also before and after: ask whether the patient agreed in writing before the ad is published.
- If the idea needs a price, offer or promise that is not in section 1, ask for that fact.
- One idea can become several versions: change the headline and keep the photo.

House style for photo ads, chosen by the user on 28 December 2026: ad `5-kontrolli-2027` in `brand/ads.json`. Copy that entry and change the photo and words. `*word*` in the headline prints it in teal (one key word only), `"button"` is the call to action, `"badge": true` adds the Google rating from `rating` and `rating_source` (check the number first). Move or drop the badge if it covers a face.

Other layouts:
- Tips post: copy ad `6-keshilla` (`"layout": "list"`, `items` holds up to four short rows). Use only widely accepted dental advice and ask the dentist to check it.
- Offer: add `"price": "..."` and `"price_label": "..."` to a photo ad. Use only a price the user gave, and ask until when it is valid.

## When the user only says hello, "fillo" or "ndihmë"
Offer these choices in one short message, in Albanian: 1. reklamë me foton time, 2. këshillë për pacientët, 3. ofertë me çmim, 4. postim për festë, 5. ndryshim i një reklame ekzistuese. Then ask for one thing only: the photo or the idea.

## Final check before handing over an image
Spelling with ë and ç, phone number, address, price and date, faces not covered by text, and patient consent. Give both sizes and the caption text ready to copy.

## 5. Deliver
Images, copy ready to paste, and the launch plan: one messages campaign, four ads in one ad set, no changes for 7 days, compare cost per message and how many messages become bookings, stop the two weakest, make two variants of the winner. Label budgets as suggestions. Never publish or spend without the user's clear approval.
