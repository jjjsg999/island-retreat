# Working on Island Retreat

- Never push to `main` or publish to the main address without the owner's clear yes. Pushing another branch gives a test link.
- Hana, Emi and Ren are our own, built by `tools/emi` from the public domain MakeHuman body. (On the branch `yoga`, Hana and Ren are still Microsoft Rocketbox people, MIT, notice in `public/people/LICENSE.txt` there.) Photographs of athletes teach proportions and clothes only: never a real person's face, name, club or brand.
- Naomi comes from a figure that the owner supplied (`tools/emi/guest`). Never change her shape without the owner's yes. She was made on the free plan of Modddif (Creative Commons): the credit in the app, under Sound, must stay.
- Sayo, the mentor of the sleep pages, comes from a figure that the owner supplied. She has two figures: `sayo` sits (`tools/emi/seated`), and `sayo-stand` stands, in the same shirt with plain shorts under it in the colour of the shirt (`tools/emi/standing`). The shirt is never longer than on the seated figure. Never change her shape or her clothes without the owner's yes. The seated figure only does what can be done sitting, the standing one only what can be done standing. She was made on the free plan of Modddif (Creative Commons): the credit in the app, under Sound, must stay.
- Sayo has two resting faces that take turns, as the owner asked: her calm face as supplied, which comes first in every session, and a warm one with a small smile (`public/js/alive.js`). Expressions move her face, they never change its shape at rest. Never a fixed grin.
- Nagi, who leads what is done lying down, comes from a figure that the owner supplied (`tools/emi/lying`). Never change her shape, her clothes, her picture or her position without the owner's yes. She was made on the free plan of Modddif (Creative Commons): the credit in the app, under Sound, must stay.
- Emi keeps her present body until the owner asks for a change.
- The cherry terrace and the resting room (`tools/room/terrace.py`, `tools/room/rest.py`) are our own design. The owner's photographs of an inn guide mood, light and layout only: no real hotel's name, logo, photograph or recognisable furniture. After dark both stay dim, because the sleep pages use them.
- No weight, BMI, body score or "fitness age" anywhere.
- Yoga needs no phone, sensor or board, and gives no score.
- This repository is public. No real family names, room keys or other secrets in it.
- The phone is never carried in a pocket.
- The trainer mirrors the player: when the words say "your right", the trainer moves to the right-hand side of the screen. On the mat, seen from the side, right and left are the trainer's own.
- Every exercise in `public/js/courses.js` names a real source. Golf uses TPI and SuperSpeed only, and stays off the public address until both agree in writing.
- The sleep pages encourage and never alarm. No diagnosis, no score, no clock on the dark page, nothing bright at night. What a doctor should hear about comes first and is said calmly. The answers stay on the device: never send them anywhere. What is said about sleep in `public/js/sleep.js` names a real source.
- After changing words in `public/js/sessions.js`, `public/js/courses.js`, `public/js/sleep.js` or `public/js/lying.js`, record them again and run `tools/sound/hear.py`, then `tools/sound/lips.py` for Sayo and Nagi, then `tools/sound/beats.py` for Sayo.
