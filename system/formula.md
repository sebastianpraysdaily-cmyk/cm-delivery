# Formula (auto-updated by analyze.py)

Videos scored: 10 (only those 36h+ old). Score = how far a video beat the account average (0 = average).

## Video scores
| Video | Score |
|---|---|
| Liar Pt4 | +0.80 |
| Gaslighting Phrases | +0.75 |
| Manipulator Pt8 | +0.62 |
| Liar Pt5 | +0.40 |
| Fake Apology | +0.32 |
| Fake Friend Pt3 | +0.08 |
| Manipulator Pt9 | +0.04 |
| Holiday Guilt Trips | -0.67 |
| Manipulator at Thanksgiving | -1.47 |
| Black Friday Tricks | -1.49 |

## topic
| Value | Videos | Effect (shrunk) |
|---|---|---|
| liar | 2 | +0.24 |
| gaslighting | 1 | +0.19 |
| manipulator | 2 | +0.13 |
| apology | 1 | +0.08 |
| fake_friend | 1 | +0.02 |
| holiday | 3 | -0.60 |

## item_style
| Value | Videos | Effect (shrunk) |
|---|---|---|
| phrase | 3 | +0.07 |
| type | 7 | -0.10 |

## hook_style
| Value | Videos | Effect (shrunk) |
|---|---|---|
| every_x_has_tell | 2 | +0.24 |
| every_x_has_move | 2 | +0.13 |
| claim | 3 | -0.07 |
| every_x_has_one | 3 | -0.34 |

## slot_ct
| Value | Videos | Effect (shrunk) |
|---|---|---|
| 11:00 | 3 | +0.33 |
| 15:00 | 1 | +0.16 |
| 19:00 | 3 | +0.07 |
| 20:00 | 1 | -0.17 |
| 14:00 | 1 | -0.37 |
| 17:00 | 1 | -0.37 |

## len_bucket
| Value | Videos | Effect (shrunk) |
|---|---|---|
| 57-62s | 5 | +0.26 |
| >62s | 2 | -0.23 |
| <57s | 3 | -0.25 |

## Next batch
- **Exploit (video 1):** topic=liar, item_style=phrase, hook_style=every_x_has_tell, slot_ct=11:00, len_bucket=57-62s
- **Test (video 2):** same as video 1 but change ONE attribute: the least-tested dimension is `slot_ct`.
- Never retest a value that scored below -0.5 with 3+ videos (holiday, etc.).
