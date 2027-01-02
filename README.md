# Nicostudio

The factory behind **Nico Was Warned** — animated horror shorts starring Nico,
a stick figure who always gets warned and never listens.

Everything here runs for free on GitHub Actions: no laptop needed.

## How it works

```
stories/epXXX.json  ──►  render.yml (GitHub Actions)  ──►  private draft release
   (written by Claude)       voice · animation ·             part1.mp4, endA.mp4,
                             captions · sound                endB.mp4 + meta.json
                                                                   │
                                     you approve on your phone ◄───┘
                                                                   │
                                Buffer publishes Part 1 ──► votes (A/B) ──► winning ending
```

## Pieces

| Folder | What it does |
|---|---|
| `engine/` | Drawing engine: characters (Nico, landlord, shadow figure, doorman, the woman from floor five, Nico's copy, Mrs. Ortiz, the mall Santa, the thing under the ice), sets (bedroom, hallway, attic, front door, house, gas station outside/inside/window, elevator, apartment lobby, Old Mill Road, inside the car, cornfield + crop circle, sunny street, mall + photo booth, frozen lake + under the ice), props, overlays (notes, walkie, livestream chat, phone post, elevator buttons), camera, lighting, captions |
| `audio/` | Narrator voice (Chatterbox, MIT), radio/phone/old-man voices (Kokoro, Apache-2.0), synthesized sound effects and ambience |
| `stories/` | One JSON file per episode: three videos (Part 1, Ending A, Ending B), each a list of shots |
| `render.py` | Turns a story JSON into finished 1080×1920 videos |

## Rules every video follows

- Characters never pass through objects: sets have a back layer and a front layer (blankets, floor edges) drawn over characters.
- Text inside phones, notes and signs is auto-fitted to its box.
- Nico never speaks — only breathing, gasps and other sounds. A calm narrator tells the story.
- Each video lasts more than 1 minute (TikTok Creator Rewards requirement).
- Horror through suspense, never gore (keeps the channel ad-friendly).

## Narrators and learning (Jan 2027)

- Top-level story field `"narrator"`: `narrator` (original soft American man), `narrator_deep` (low, grave man),
  `narrator_woman` (warm, close woman), `narrator_british` (dry British man). One narrator per story, in all of its videos;
  a different one from the story before. Leave it out = `narrator`. Creature voices still go in the shot's `"voice"`;
  avoid `old` (British) next to `narrator_british`, and `woman` next to `narrator_woman`.
- **Owner's verdict after hearing the samples (Jan 1, 2027), overrides any other list of voices:** use `narrator_british`
  (his favorite, use it most often), `narrator_woman` and the original `narrator`. Do NOT use `narrator_deep`: he did not pick it.
  Still never the same narrator two stories in a row.
- `metrics.json`: real numbers of every post, saved once a day by the Publish workflow.

## Render locally

```
pip install --extra-index-url https://download.pytorch.org/whl/cpu chatterbox-tts kokoro-onnx soundfile scipy pillow
python render.py stories/ep001.json            # all three videos → out/ep001/
python render.py stories/ep001.json --only part1 --preview   # fast low-res check
```

## Roadmap

- [x] Animation engine, voices, sound, Episode 1
- [x] Cloud rendering (GitHub Actions)
- [ ] Approval from the phone (GitHub issue per episode)
- [ ] Publishing through Buffer's API + A/B vote counting on YouTube comments
- [ ] Weekly story writing by a Claude scheduled task

## Camera toolkit (Dec 9, 2026)

Every new story should use these, smoothly and with purpose (example: `tests/ep004_cam.json`):

- **Several angles per location.** Driving: `car_side`, `car_front` (Nico through the windshield, actor
  `nico` x=470 y=1060 s=1.3 face=0 pose=`wheel`), `car_rear` (back seat: back of his head, road ahead,
  rear-view `mirror` = eyes/scared/closed/copy/empty, `copy_window`), `pov_drive` (first person: his hands on
  the wheel, `shake`, `phone`, pan `cam.cx` to about -380 to look out of the driver window, `copy`,
  `copy_close`, `copy_knock`). Build the same kind of multi-angle coverage for every new location.
- **First person shots** for sensations: `"trans": "blink"`, `cam.sway` (breathing / handheld),
  `"pulse": {"bpm": 120, "k": 1}` (picture throbs with the heartbeat; pair it with the `heartbeat` sfx).
- **Camera moves**: any cam value can be `[start, end]` (smootherstep eased) or
  `{"ab": [a, b], "t": [t0, t1]}` (move only inside that part of the shot: a quick pan / whip).
  `cam.tilt` = dutch angle in degrees. `cam.hits` = short violent shakes. Transitions: `"trans"` =
  `blink`, `whip`, `whip_left`, `fade`.
- **Two-part endings**: the last shot of Part 1 freezes time: `"freeze": {"from": 0.0}` + overlay
  `{"type": "choice_clock", "a": "...", "b": "...", "a_from": 0.3, "b_from": 0.52, "clock_from": 0.08,
  "seconds": 10, "cta": "COMMENT A OR B", "cta_from": 0.84}` + sfx `timestop` and `tick`.
- **Narrator rhythm**: `"pace"` per shot time-stretches the narration without changing the pitch
  (about 0.88-0.95 for slow dread and reveals, 1.1-1.2 for chases and panic). The voice must follow the picture.

## House toolkit (ep007, Dec 10, 2026)

- `engine/proj.py`: tiny 3D camera for rooms. A room drawn from two cameras keeps the same layout and scale.
  Sets `living` (views `front` / `cam`, 3 layers: room, couch, armrests + coffee table), `emma_room`
  (`room` / `cam` / `crack`), `hall` (`out` / `in` / `top` = ceiling camera; `cam_z` dollies), `entry`
  (flat side view of the front door), `monitor_pov` (baby monitor in Nico's hands) and `tv_room`.
- Shot `"nightvision": {"fisheye": 0.14, "hud": {"label": "CAM 1", "time": "11:52:01 PM"}, "glitch": [p]}`.
- Shot `"inset"`: screen inside the screen (`rect`, `shot`, `crop`, `hud`, `from`, `until`, `off_at`).
- Characters `watcher` (stand / sit / crouch / head), `watcher_top`, `nico_top`, `nico_back`, `emma`
  (neck stretch + bend). Nico poses `hold2`, `lead`, `lap`; `pose2` + `arm_k` blends two poses; `wave`.
- Sitting: Nico `sit_knee` / `sit_foot` (px at s=1 below the hip: knees and shins drawn in front of the seat),
  watcher sit `knee_dy` / `foot_dy`. POV hands on the monitor are one solid silhouette (palm, finger, thumb).
  Watcher `mode: head` + `grab` 0..1: its hands lunge up and grip the camera.
- The A/B clock has only the ticking hand (no coloured wedge); default layout A 330, clock 620, B 910.
- `"cap_y"` moves the captions (0.12 above the monitor); `changes` also take `"front_actor"`.

## Glitch finder (Dec 10, 2026)

`python tools/qc.py stories/epXXX.json` renders every shot and writes `qc/epXXX/` (not committed):
contact sheets of every shot, `report.txt`, and zoomed images of everything suspicious:
**POP** (the picture jumps between two frames 1/15 s apart: something appearing, teleporting or snapping;
expected jumps like transitions and hits are labelled), **TOUCH** (two characters' drawings overlap:
hand-holding is fine, a head passing through a head is not), **TINY** (unreadable actor) and **TIMING**
(narration that won't fit the shot). It would have caught ep007's stretched head entering Nico's face.
It points at places to judge; the judging is still done by looking.

## Camp + laundromat toolkit (ep008-009, Dec 11, 2026)

- `engine/sets_camp.py`: 3D campsite. Set `camp` (views `trail` = the trail camera on its tree, `near`, `carry`
  = the camera carried by the creature (cam_x/cam_z/yaw animate, `bob`), `tree` (strap `cam` / `empty`),
  `ground`, `top`, `crane`), `ir: true` + shot `nightvision` = infrared photo. `split` puts nearer trees and
  the tent in front of actors. Set `tent` (views `front`, `back`, `corner` = Nico's eyes, `selfie`),
  `corner_dark` + `led_px/led_py` hide something in the back corner with only its red light showing, `beam`.
  Set `phone_pov` (TrailLink app: `stamp`, `count`, `clock`, `banner`; the photo is the shot's `inset` at PHOTO).
- Characters (`engine/chars_camp.py`): `pale` (modes stand / crouch / face / hug / pov, `grin`, `tilt`,
  `hold: cam`, `raise_k`, `dim`), `sleepbag`, `trailcam`. Nico prop `phone_back`.
- HUD `{"style": "trail", "label", "extra", "time", "still": true}` = trail-camera photo stamp; nightvision
  `"still": true` freezes the noise (a photo).
- `engine/sets_laundry.py`: 3D laundromat `laundromat` (views `wide`, `street`, `dryer` (cam_x dollies to
  dryer 9), `room`, `low`): `face9` (the face behind dryer 9's glass), `fog9`, `write9` (BEHIND YOU wiped
  into the fog), `door9` (opens; whatever is inside stays visible in the drum's shadow), `inside9`
  (Nico tumbling), `coin9`, `timer`, `spin9`, `flicker`. 2D sets `drum` (inside the drum looking out) and `panel`.
- Character `dryer_man` (`engine/chars_laundry.py`): mode `pose` k 0..1 pours out of the door and folds onto the
  floor, 1..2 unfolds to full height; `stand` (`bow`, hands `hl_/hr_`, part `hands` for top_actors); `arm`;
  `head`; `talk` animates the mouth. Voice `dryer` in audio/tts.py.

## Zero-glitch rules (Dec 15, 2026 - owner feedback: things appearing from nothing, floating, on top of each other)

The glitch finder now also reports, for every character drawn alone:
- **APPEARS**: a piece shows up in the middle of the frame from one frame to the next (an arm that pops in next to
  the pet flap instead of sliding out of it). `appear_*.png` shows it in red.
- **DETACHED**: the drawing falls apart into separate pieces inside the frame (a floating hand, a mug hanging in the
  air because the rest of Nico is cut off by the frame edge). `detached_*.png` colours each piece.
- **HIDDEN**: which part of each character the set covers (red). Check that the RIGHT object is in front.
- `--shots 3,7,12` re-checks only those shots after a fix (fast).

Rules that come with it (all of them must be true before pushing):
1. Nothing appears or disappears in view. Never use an actor's `from`/`until` to make it pop in: it must enter
   from a frame edge, from behind something that hides it at that moment, or through an opening it visibly
   passes (an arm grows out of the flap: start with only the fingertips at the opening and extend the arm).
2. Every limb is attached to a visible body or leaves the frame at an edge; every held thing is in a hand.
   Never frame a character so that only a hand or a prop is left inside the picture.
3. Everything rests on something: feet on the floor at the place's floor height, objects on surfaces, seats
   under sitters. Furniture never stands on other furniture (draw order follows the camera: far things first).
4. When two objects overlap on screen, the one nearer the camera is drawn on top, in every angle of the place.
5. Zero unexplained APPEARS / DETACHED / POP lines and every HIDDEN / TOUCH image judged, then a second fresh
   reviewer pass on the FINAL version that finds nothing, before the push.

## Farm toolkit (ep013, Dec 15, 2026)

- **World actors**: in sets listed in `scene.WORLD` (now `farm`) an actor can stand at world metres: `wx`, `wz`, `wy`
  (floor height; porch / room = 0.5) instead of `x` / `y` / `s`. The engine works out its place and size for that
  camera in every frame and depth-sorts it with the scenery, so moving cameras and walking actors always match.
- `engine/sets_farm.py`, set `farm`: field, porch, house and front room in one 3D world; the camera is free
  (`ex ey ez`, `tx ty tz` or `pitch` / `yaw`, `F`). Every sunflower is a 3D head that faces a point (`hx hz hy`) and
  can turn to another (`h2x h2z h2y`, `turn` 0..1, `spread`, `wave: near`), bend towards a point (`lean`, `lx lz`,
  `lean_stop`), be pushed aside (`rk`, `rx rz`, `r0x r0z` trail, `debris`). `skip` / `clear` keep spots and the
  camera's track free. `lamps` = warm lanterns, `dawn`, `glow`, `note`, `door`, `bolt`, `see_in`, `smear`.
- Dolly zoom: animate `ez` and `F` together so F / distance stays constant.
- `engine/chars_farm.py`: `hale` (`smile`, `talk`, `real`, `hat` slides off, `petals`, `open_` folds the face open,
  `eyes_open`, `blink`, `crouch`, `finger`, `nohead`), `hale_top`, `nico_above`, `nico_crouch`, `cover_arm`, `boots`
  (`roots`), `bloom` (`stem_to`, `reach`, `close`, `inner`), `new_flower`, `nico_walkaway`, `pov_lantern`.
- Held lanterns: `prop_kw: {"hang": true}` hangs the lantern from the fist by its handle. Sfx `stems`, `crash`, `unfold`, `slap`.

## X-ray + toll road toolkit (ep014-015, Dec 16, 2026)

- **Lit places**: a world set can give `LIGHTS[set] = fn(set_kw) -> fn(x, y, z) -> (r, g, b)` (scene.LIGHTS): every world actor is
  then multiplied by the light of the spot it stands on (`tint` on any actor does it by hand).
- `engine/xfilm.py`: X-ray pictures drawn as density (tissue, bone, bone over bone) and mapped to cold blue-white film. Kinds
  `wrist` (`n` lights up the eleven fingers one by one), `folded`, `last`, `bodies`. Full-screen set `xfilm`.
- `engine/sets_xray.py`: set `xroom` (free camera; `lamp`, `box` + `film` on the light box, `door`, `bolt`, `tube`, `panel` = the
  fluoroscope: `bodies` are the skeletons of whoever stands behind it, at the same `wx` / `wz`) and `xhall` (`off` = lamps beyond it dead).
- `engine/chars_xray.py`: `nicox` (Nico with the bandage, hands `hl` / `hr` relative to his feet, `rear`), `nurse` (`fingers` + `sill`,
  `creep`), `wheelchair`, `doctor` (`mask`, `grin`, `glare`), `unfolded` (`k` joint by joint, `press`, `reach`), `hold_arm`.
- `engine/sets_toll.py`: set `toll`: booth (seen from inside, outside or above through its skylight), gate, lamp post and a
  parametric `car` (`z`, `n` passengers, `turn` + `look`, `peek`, `crane`, `dome`, `back` door, `empty`), `peer` (heads at the window),
  `crawl` (the creature on any 3D `path`: `adv`, `heads`, `step`, `tail`, `from_car`). Set `tollwall` = the photographs.
- `engine/chars_toll.py`: `thead` = heads that are little globes and can look any way (`yaw`), `kind: nico` + `grow` grows his face.
- `whip` transitions are now one smeared picture that goes on past its edges (no double image, no black bar).

## Aquarium toolkit (ep016, Dec 17, 2026)

- `engine/sets_aqua.py`, set `aqua`: viewing hall + deep tank + dive lock in one 3D world, free camera in the hall, in the tank looking
  back at the hall, or `inlock` (both directions). `divers` (hose to a 3D point, lamp, bubbles), `beast`, `eye`, `lure` (light on a stalk),
  `door`, `hatch` + `gush`, `lockw` (water level), `lever`, `lockhose` (`hoist` = over the pulley), `beam`, `puddle`, `ink`, `power`, `sun`.
  Set `tunnel`: glass tunnel with `belly` (+ `hang` divers), `sign`, `realexit`, `jaws`, `dead` (lamps die behind him). Sets `boardpov`, `lastlight`.
- `engine/chars_aqua.py`: `diver` (`tag`, `board`, `pound`, `tap`, `no`, `limp`, `toes`, `fall` + `drag`, `pour`, `visor: light`, `fog` + `wipe`, `open_`,
  `refl`, `rear`), `wipe_hand`, `nico_spell` (pupils grow, `smile`), `nicoh` (exact hands), `cap_lost`; functions `eye`, `maw`.
- Any value can be `{"keys": [[p, v], ...]}` (eased from key to key: up, hold, down). `hr_at: {x, y, z, k}` on a world actor = his hand stays on
  that 3D point (a lever) whatever the camera does.
- Captions: use `cap_y` (0.13 or 0.78) whenever the default place would cover a sign, a visor or a name plate.

## Snow + play center toolkit (ep017-018, Dec 18, 2026)

- `engine/sets_snow.py`, set `snow`: Maple Court in one 3D world (street, Nico's house with his upstairs bedroom at floor y = 3.0,
  the Millers' house across the street). The camera can be anywhere, including inside the bedroom looking out of its window (the street
  is drawn through it), or outside looking in (the room shows through the window). `sman` = the snowman (3D spheres, coal on the
  sphere surface, `yaw` / `hyaw` / `hpitch` / `hroll`, `breath`, `mouth_breath`, `chunk_k` (a slab falls off: grey skin), `wet`, `droop`,
  `headoff` (the head snow splits in two and falls; the coal stays: eyes + teeth), `slump` (the body snow sinks; the thin thing inside
  stands, arms folded until then), `rise`, `grin`, `eyes`, `blink`, `wave`, `reach` (its fingers curl in over the frame edges)).
  `trail` (1 = groove across the street, 2 = on to the front door), `spot_a` / `spot_b` dents, `nprints`, `lump_x/z`, `door`, `bdoor`, `slush`,
  `puddle`, `fog` (breath on the window), `flash` (flashlight), top layer `frost` + `frost_x/y` (ice grows over the lens, a last clear hole).
- `engine/sets_fun.py`, set `fun`: the play center. Two tubes (`TUBES`) are real cylinders with round bubble windows that show what is
  behind them, from inside or outside; actors inside a tube are clipped to it. `prints` (handprints growing deeper in), `phone` light,
  ball pit with ~2000 balls in 3D: actors standing in the pit are hidden below the surface; `hole` / `hole2` (balls part round a body),
  `ripple` = {"path", "u", "k"} (a hump moves under the balls and leaves a dark furrow), `bulge`, `splash`. Set `clipboard` (closing sheet).
- `engine/chars_fun.py`: `funkid` (modes stand / face / hand / crawl / crawl_front; `cover` hands over its eyes, `peek`, `lunge`, `balls`
  roll off its hat, `open_`), `nico_crawl`, `pov_crawl` (first-person crawling hands with the phone), `pov_press` (his hand pressed on
  glass), `nico_peek`. World actors can take `anchor` (metres above the feet where the drawing is pinned, for close tilted cameras).
- Voice `child` (a little girl's whisper) in audio/tts.py. Sfx `snowcrunch`, `snowsteps`, `drip`, `snowslide`, `deepbreath`, `frost`, `tubethump`,
  `balls`, `squeak`, `buzzer`.

## Krampus toolkit (ep019, Dec 20, 2026)

- `engine/sets_krampus.py`, set `basement`: the fire hall basement in one 3D world (free camera): the costume rack (bar at 2.75 m,
  13 slots `SLOT(i)` at z 5.6), wooden stairs up the right wall to the only door (`door`, `stairs_light`), mask shelves, boiler,
  table, banner, small window. `lamp` / `flick` (old tube), `night` (tube off: cold dim light), `flash` (phone light),
  `count` 0..13 = numbers popping over the slots (13th in red). Set `basket`: first person inside the wicker basket on its back
  (`turn` its head round, `tongue` hangs down to us).
- `engine/chars_krampus.py`: `krampus` (`hang` 1 = an empty costume on its `hanger` with a `tag`, 0 = standing on its hooves;
  `eyes` 0 empty holes / 1 yellow goat eyes, `blink`, `turn` = real 3D head yaw incl. the back of the head, `drop`, `loll`, `steam`,
  `sniff`, `tongue`, `walk`, `crouch`, `rear`, `basket` + `basket_nico`, `hl` / `hr`, `ring` (cowbells swing), `nico_in` = Nico in a
  costume (his eyes in the holes, his sneakers, `kick`)), `kmask`, `pov_phone`, `kgrab`, `eyeholes` (`down` = mask pulled over the
  head), `pov_blanket`, `coat`, `backpack`, `badge`.
- Sfx `cowbell`, `hooves` (`wood`), `claw`, `tube`.

## Paper calendar + Yule Cat toolkit (ep020-021, Dec 21, 2026)

- `engine/chars_paper.py`: the paper man, a flat sheet in the 3D world. `sheet` (any world set can draw it: `pman` = `x z y yaw`, `edge` = only a thin
  line, `curl` + `cexp` bend the page over, `split` = z of somebody it folds over, arm angles `al ar bl br`, `grin`, `eyes` = real eyes behind the holes),
  `flat` (`slide`: he slides over the floor from under a door), `paper_arm`.
- `engine/sets_paper.py`: sets `phall` (hall with stairs, front door with mail `slot`, `drift`), `pbed` (bedroom: desk, `cal` = the calendar with its real
  pictures, `bolt`, `crack`, `dawn`, `cap_x/z`), `calendar` (face on: `open`, `tape`, `tear`, `hand_x/y`, `tint`, `you_*`, `reach`; `DOOR(n)` = centre of a door;
  the pictures are real renders listed in `pic_specs()`), `youpic`. Set `snow` also takes `pman` and `slotk`.
- `engine/sets_yule.py`, set `cottage`: log cabin inside and outside in one world (`door`, `sash`, `day`, `lamp`, `boots`, `sweater`, `ripple`, `pprints`, `lights`,
  `mound`), the cat: `cat` (curled round the cabin), `mass` + `slide` (fur passing the windows), `flash` on fur, `claw`, `eye` in the window, `burst` (paw through the wall).
  Set `cateye`: its eye fills the frame (`pupil`, `lid`, `refl`). Sfx `purr` (`stop` = the second it dies). Prop `flash_side`.

## Pub + Mari Lwyd toolkit (ep022, Dec 22, 2026)

- `engine/sets_pub.py`, set `pub`: The Grey Mare, an old village pub, in one 3D world (free camera): the bar counter (x -3.2..2.0, z 6.6..7.3,
  top 1.1 m), back-bar bottles, the old skull on its hook over them (`skull` = {yaw, pitch, jaw, eyes, blink, look} or {"gone": 1}),
  frosted small-paned windows and the street door on the left wall (`fdoor`, `bolt`, letterbox), the back door on the right wall (`bdoor`,
  `latch` lifts), the sepia photo of the old Mari Lwyd party, fireplace (`fire`), tree and lights (`xmas`), `street`, `frost_blur`.
  An actor standing OUTSIDE the left wall (wx < -4.5) is seen only blurred through the frosted glass (or directly through the open door);
  one outside the right wall through the open back door. The long counter is depth-sorted by side (who is on the camera's side of it is in
  front); an actor above the counter top over its footprint, or with `over_bar: true`, is drawn in front of it (an arm reaching over it).
  `TABLES` / `BARSTOOLS` keep the walking paths clear.
- `engine/chars_mari.py`: `skull()` = a horse skull built from ellipsoid cross-sections so it turns smoothly (`yaw` 0 = facing us, `pitch`,
  `jaw` opens on its hinge, `eyes` 0 green bottle glass / 1 wet real eye, `blink` lid). Actors `mari` (the sheet: `head` 0 empty neck hole /
  1 skull, `tall`, `bend` + `bend_dir`, `walk` steps under the hem, `hands` + `hl`/`hr` + `grip` (long grey hands out of slits), `drop` +
  `gallop` (four long grey legs), `feet: "nico"` (his sneakers dangling under the hem), `ribbons`), `skull`, `nico_skull` (holding it,
  `hold_y`, `out`), `nico_crouch_skull` (`clamp` = hands over its jaw), `nico_top_skull`, `mari_top`, `mari_hang` (upside down from a beam),
  `mari_neck` (first person: the neck hole coming down at us past the counter edge; `sheet: 0` = only the edge), `sheet_fall`, `pov_sheet`
  (inside the sheet lifting the skull), `mari_lunge` (+ `grab`).
- Shot `"glasseye": {"k", "r"}` = looking through the skull's old green glass eye (bulging, green, bubbles, a bone socket round it).
- Sfx `carol` (wordless men's voices, the old Welsh tune 'Nos Galan'; `muffle`, `start`, `pitch`, `voices`) and `clack` (a bony jaw).

## Santa tracker + night bus toolkit (ep023-024, Dec 23, 2026)

- `engine/sets_xmas.py`: set `lroom` (living room on Christmas Eve in one 3D world: fireplace with a real firebox, tree, couch, coffee table
  with the plate of cookies (`bite`) and the glass of milk (`prints`), pendant lamp (`swing`), roof steps shaking plaster `dust` down,
  `soot`/`pile`, `inside` = camera in the firebox looking out), `xhall` = sets_paper.phall + `arch` (lit archway to the living room),
  `mdoor` (Mia's door on the landing) + `ash` (the thing on the ceiling), `tracker` (the Santa-tracker app full screen: street map with the
  sleigh landing, floor plan with YOU / SANTA dots moving along a `trail`), `flue` (straight up the chimney, `climb`). Any world set here
  takes `tab` = first-person tablet in Nico's hands (the baby-monitor hands) showing the app, `drop` on the glass; `grab` = hands on the lens.
- `engine/chars_xmas.py`: `ash()` = a 3D ceiling crawler (limbs with IK, `walk`, `neck` lowers the head, `look` turns the face to a point,
  `grin`/`jaw`, matted beard, ragged Santa hat), `nico_tab` (Nico holding the tablet, sitting or walking), `pov_tablet`, `grab`.
- `engine/sets_bus.py`: set `bus` (city bus interior, the street streams past the windows, `lights`/`flick`, `under` = a bridge swallows the
  street, back benches facing each other, `untie` overhead hands), set `busout` (the bus driving through the snowy street).
- `engine/chars_bus.py`: `santa_man` (cheap Santa suit; `sleep`, `lift`, `beard`, `thing` = grey face, `grin`, `hush` = finger to the lips),
  `sack` (`squirm`, `bulge` + `hand`, `face`, `empty`, `top`, `man`), `crawler`.

## Grandma's house + reindeer farm toolkit (ep026-027, Dec 25, 2026)

- `engine/sets_gran.py`, set `gran`: Grandma's front room + front yard in one 3D world (door with peephole / deadbolt `bolt` / mail slot
  `flap` + `mail` = a card pushed through that falls face up, window with lace curtains, closet `closet` 0..1 (the camera can stand inside it),
  tree, armchair, fireplace with cards; outside: porch light `porch`, shovelled path, smooth snow, fence, the empty lot with the lone chimney).
  Camera outside looks into the lit room through the window (the room and the people in it are drawn on a layer masked by the glass).
  Set `hcard` (one card full screen: `card` spec, `back` text, `lid` text, surface floor / mat / lid, light night / morning), `hcards`
  (overhead: the shoebox + cards by year). `card_img(spec)` renders a card (its photo is `chars_gran.draw_photo`, live: eyes can move).
  Shot `"peephole": {"k": 1}` = looking out through a door viewer (fisheye in a round brass hole).
- `engine/chars_gran.py`: `hollis` (`m` = father / mother / girl / boy; same fixed smile, never blink; mother's camera `cam_k`; `hl` / `hr`,
  `hands_world` with `hl_at` / `hr_at`; `part: arms`), `hollis_rear` (seen from behind: `walk`, `arm_out` + `arm_dir`, `cam_k`, `hr`), `extra`.
  World actors now also take `hl_at` (like `hr_at`, for the left-of-screen hand).
- `engine/sets_deer.py`, set `rfarm`: the Christmas tree farm at night (pen fence with string lights, `gate`, barn with lamp, trough, tree
  rows, `clean` = [x, z, r] untouched snow circle, hoof prints, `beam`), top layer `grab` = {"k", "hx", "hy", "hs"}: its antler-arms grip the lens.
- `engine/chars_deer.py`: `reindeer` (profile: `head` down, `shake`, `shiver`, `walk`), `fifth` (`rise` onto its hind legs, `walk`, face-on head
  with forward human eyes `blink` / `look_x` / `look_y`, `smile` (the head stretches), antlers `curl` like fingers and `hands` 0..1 = they open into
  two long grey hands, `snow` on its back, `ant` False hides them; use `anchor` ~2.6 for close upward shots of it standing).

## Bakery + Frau Perchta toolkit (ep028, Dec 27, 2026)

- `engine/sets_bakery.py`, set `bakery`: old Mr. Hofer's bakery in one 3D world (free camera `ex ey ez` / `tx ty tz` or `pitch` / `yaw`, `F`).
  Kitchen x -3..3, z 0..6.5: the old brick bread oven on the back wall (arched opening, iron door `oven` 0..1 swings flat against the bricks;
  an actor standing inside the oven (z > 5.45) is only seen through the opening; `workers` 0..1 = pale faces of the old workers coming forward
  in its dark), the sink counter + the night window over it (actors with `"refl": true` are drawn faintly IN the glass: give them the mirrored
  z = 13 - z, face 0), steel worktable with the porridge `bowl`, `dirty` / `clean` bowls, `coins` n on the counter, flour sacks, bread shelves,
  the clock on the left wall (`clock` = hours, e.g. 3.17), the walk-in cooler (`cooler` 0..1; the camera can stand inside it: x < -3, the
  kitchen shows through its small window; `frost` 0..1, `wipe` 0..1 = a round hole melting in the frost, `breath` = his breath clouds, `phone`),
  the back door (`bdoor` 0..1: the yard is drawn through the doorway and its window; actors outside are clipped to it, the light on them blends
  across the threshold), `lamp` / `sink` / `xmas` lights, `flour` + `fprints` = [[x, z, "goose"|"boot"|"sneaker", yaw], ...] (`track_prints()`
  makes a walking line). Outside (camera x > 3): the yard in the snow, the stump with its bowl (`sbowl`), pines, `track` / `track2` (her prints
  out and back), `ntrack` (Nico's), `day`, `snow`, `porch`.
- Sets `bphone` (the folklore article on his phone: `lines`, `hl` + `hl_k` = a marker sweeping over a line, `scroll`; don't zoom it with the
  camera - the text would re-wrap), `bcoins` (the silver coins with old dates), `sink_pov` (looking down into the sink: his hands on the sponge,
  `k` = her long hands closing over them, `scrub`).
- `engine/chars_perchta.py`: `perchta` (2.5 m; `rear`, `walk`, `bend` 0..1.3 (over 1 she crouches), `look`, `sniff`, `grin`, `eyes`, `blink`,
  `hl` / `hr` or `hl_at` / `hr_at`, `curl_l` / `curl_r`, `hold` "bowl", `arms_over` "l" / "r" / "lr" = raised arms drawn in front of her face,
  `mode` "head" (+ `neck_to`, `rot` = upside down) / "feet", `foot_k` = how flat the goose foot looks), `phand` (a long arm from a frame edge,
  `coin` under the fingertips), `pgrab` (her face + both hands gripping the lens, `k`), `nico_bowl`, `nico_sink` (from behind, scrubbing),
  `nico_sleep`. `long_hand()` = one solid bony hand. Sfx `bootslap` (one boot, one wet slap; `snow`).

## Courtyard + parking garage toolkit (ep029-030, Dec 28, 2026)

- `engine/morse.py`: real Morse timing (`schedule`, `level`, `decoded`). A spec `{"text", "unit", "t0", "loop", "gap"}` drives both the blinking
  bulbs and the overlay `{"type": "morse", ...same spec}` (the letters being read off the lights, the marks of the letter coming in), both from
  the shot's local time, so they always agree.
- `engine/sets_court.py`, set `court`: Grandma's apartment building and Mr. Webb's across a snowy courtyard (one 3D world). Nico's spare room
  (third floor, window `NW` with the little lights `nlights` / `nmorse`, bed on legs with a dark gap under it, the plug `plug` 0..1 in the socket
  under the bed), Mr. Webb's lit window with big C9 bulbs (`wlights` / `morse`) and his dark bedroom (`wdark`). Actors under the bed are lit by
  the phone (`phone`) and the blinking only.
- `engine/chars_court.py`: `tallman` (2.6 m, Mr. Webb's cardigan and thick glasses; the neck hooks over so the head hangs in front of its chest;
  `look`, `eyes` = how much the lenses magnify its eyes, `smile` stretches the head), `bedthing` (lying under the bed; `turn`, `hr_at` = the
  hand on the plug, `reach`, `part`).
- `engine/sets_garage.py`, set `garage`: a mall parking level (`level` 1..4 changes the colour and painted numbers; level 1 has the exit gate,
  the booth and the snowy street), Nico's car (`car` = x, z, yaw, lights, brake; `incar` = a camera fixed to the car, inside it or over the
  bonnet), `gift` (on the floor, `seat`, `carry`, `lid`, `fingers`, `open`, `jolt`), `driver` (Nico at the wheel), `thing` (chars_gift).
  Rear-view mirror: shot `inset` with `"flip": true` (scene._paste_inset) + set_kw `mframe`. Full-screen `gtag`, `gpaper` (`faces`).
- Nico poses `ear` (phone at the ear) and `box` (hands on the sides of a box; draw the arms again as a front actor with `"part": "arms"`).

## Fireworks stand toolkit (ep031, Dec 29, 2026)

- `engine/sets_stand.py`, set `stand`: Mr. Dale's roadside fireworks stand by a Texas highway in one 3D world (stand inside/outside with the
  counter window, back door `door`, generator `GEN` (`gen_run`, `cord_pull`, `spill`), the fan `FAN`, light poles + bulb strings (`lights`,
  `flick` = the power dies), highway, lot, field, fences). `fw` = fireworks over the town ({"t", "col", "x", "y", "z", "s", "k"}): each burst
  lights the whole world in its colour for about a second. `truck`, `pickup`, `day`, `drag` marks, `phone`, `roof_dust`. Top layer `pov` =
  first-person hand on the pull cord.
- `engine/chars_stand.py`: the tube man as a real 3D tube (`tmen` list in set_kw): modes `dance` / `bend` (curve from its base to a `head`
  point) / `heap` (`fall` collapses it), `air` (empty and creased .. full), arms droop / flail / reach / spread, painted face (`real` pupils
  that look, `blink`, `open`, `skin: nico` = Nico's face and cap), `open_end`, `amb_k` (only the flashes light it). Actors `nico_squat`,
  `nico_top_pour`, `nico_wave2`, `nico_gascan`, `dale`. Sfx `firework`, `nylon`, `blower`, `gen`, `pullcord`, `truck`, `horn`, `inhale`.

## New Year's Eve toolkit (ep032-033, Dec 30, 2026)

- `engine/sets_terrace.py`, set `terrace`: a snowy terraced street in one 3D world (Grandpa's row: front wall z 0, houses 4.6 m wide, house i
  door centre x -0.55 + 4.6 i; the row across: front wall z -11, door centre x -0.85 + 4.6 j). `dark` = {"o0": k, "s2": k} lights out house by
  house, `open` = {"o0": k} a door across swings in (whoever walks through it is only seen through the doorway). Grandpa's hall (front door
  with frosted panes that blur whoever stands outside, letterbox `slot` + `eyes`, peephole: use shot `"peephole"` with the camera at
  x -0.55, y 1.5, z -0.06) and front room (window, `curtain` 0..1, `part` = one curtain held aside). `leg` = {"k", "path", "toes"}: a long
  black-trousered leg with a pale bare foot coming in through the letterbox along a 3D path, a knee at every bend. Set `ffloor`: first person
  looking down at his sneakers, `toes` = {"k"} (the foot comes down the runner, its toes curl round his right ankle), `yank`.
- `engine/sets_recap.py`, set `recroom`: Nico's bedroom + the dark hall (bed with `sleeper` = sleep / sit / pov / none, attic `hatch` with a
  swinging `cord` and `crack`, night window with `refl` = actors drawn faintly in the glass at the mirrored z = 8.4 - z, `phone` and `flash`
  lights, `fw` distant fireworks). Set `recap`: the phone in his hands showing the 2026 Recap (`slide` kinds title / stat / time / grid / photo
  / notif). Photos in it are real renders of the room (`PHOTOS` cameras, cached) or the drawn close-up `thumb`.
- `engine/chars_nye.py`: `footman` (rear / front, `yaw` = a real 3D head turn incl. all the way round, `knock` + `raps` = shared knock times,
  `bend`, `disguise: "grandpa"`), `grandpa`, `reid`, `guest` (pose photo / screen, `reach_r`), `cover` (his hand over the lens), `pov_recap`.
- Sfx `churchbell`, `flap` (letterbox). Note: a 2-number list is read as [start, end]: give `raps` 3+ times.

## Ice rink toolkit (ep034, Jan 1, 2027)

- `engine/sets_rink.py`, set `rink`: Holly Square's outdoor holiday rink in one 3D world (ice x -11..11, z 0..11, rounded corners, boards
  1.07 m with yellow kick plate + red cap, gate in the near boards at x -8.4..-7.4 (`gate` 0..1 swings out, `chain` 1 = locked / .5 =
  hanging open), skate hut, light poles (`rl` floods 0..1) + PA horn, strings of coloured bulbs, the big Christmas tree, brick shops round
  the square). The ice REFLECTS everything above it (a mirrored render pasted on the ice, strong on clean `lanes`, faint on `dust`):
  world actors take `"refl"`: 0 none, 1 real + reflection, 2 ONLY in the reflection, 3 = under the ice (trapped, blue, hands up against
  it); `"sink"` 0..1 pushes an actor down through the ice (only the part above shows; give the mode-3 copy the same value = feet first).
  `tracks` = skate marks cut into the ice up to `k` of their length (`pts` smooth path or `spiral` [cx, cz, r0, r1, turns, a0, dir],
  `spray` shavings at the blade, `pair` two blade lines (in snow), `w`), `scraper` lying on the ice, `flash`. From straight above
  (pitch 89.9) the tree turns into rings.
- Sets `rfeet` (first person looking down at his sneakers on dark glassy ice: `glide`, his reflection `refl` / `rin` / `rsmile`, `grab` = an
  orange-sleeved hand comes up out of the ice round his ankle) and `rlock` (his hands, the key and the padlock on the gate: `key`, `open`,
  `shape` = her blurred shape coming over the ice behind).
- `engine/chars_rink.py`: `skater` (2.3 m, frosted grey face, old ivory skating dress; `skate` real leg strokes + `rate`, profile hands behind
  the back, `lean`, `tilt`, `crouch`, `smile`, `open_`, `offer` = the hand held out palm up at the camera, `hl`/`hr`/`hl_at`/`hr_at` + `curl`
  to hold a hand, `arms` False), `skater_top`, `nico_scrape` / `nico_top_scrape` (the snow scraper), `nico_slide` (flat on his chest),
  `pov_hold` (first person: her long arms from given shoulder points close her hands over his).
- `{"keys": [...], "lin": true}` = constant speed from key to key (paths round a circle). Sfx `skate` (blade strokes, `close`), `waltz` (an
  original old-record waltz through tinny speakers: `start`, `fade_out`), `thud` (a body into the boards).

## Carolers + motel toolkit (ep035-036, Jan 1, 2027)

- `engine/sets_carol.py`, set `carol`: Nico's one-storey house on a snowy street in one 3D world (house x -4..4, z 0..7; front wall z 0).
  Front door with three small panes (`fbolt`, `dglow` = candle light through the panes) and the doorbell camera on its frame (`DCAM`),
  front window with curtains (`curtain`), two side windows on x = 4, back door with a glass top half (`bbolt`) and the kitchen window.
  Inside: tree, couch, coffee table, floor lamp, kitchen counter / sink / fridge (against the back wall: always drawn behind actors),
  table + chairs; `wet` = melting snowy boot prints ([x, z, yaw], `wet_k`), `cold` 0..1 = frost creeps over every pane and the light
  turns blue. Outside: porch with posts and roof, path, yard with the carolers' footprints, street, houses across (Mrs. Alvarez's lit
  window), lamp post with the MISSING poster (`poster_img()`), neighbours, side yard, `ladder`, eave lights half taken down (`lights_k`).
  Actors outside the walls are seen through the real window / door glass from inside; from outside, the lit room shows through the glass.
  `feed` = {"label", "time", "badge": LIVE | REPLAY, "zoom", "zx", "zy" (digital zoom, continuous softening), "scrub", "poster"}: the
  whole picture becomes the doorbell camera's fisheye feed (camera at DCAM). `count` = {"pts", "n"} numbers popping over moving heads.
  Set `cbook`: the members' page of the songbook pressed to the back-door glass (`names`, `ink` = the fresh name, faces blurred behind).
- `engine/chars_carol.py`: `caroler` (m = lead / bonnet / muff / young / dunn; face 0 / ±1 / "rear"; `hyaw` = a real 3D head turn with
  the back of the head growing smoothly, `hpitch`; `sing` = the round "oo", `gape`, `eyes` = lid, `walk`, `candle` (a steady flame: it
  never flickers) / None, `lean`, mode "up" = seen from straight above looking up), `puff` (breath fog: `dir` or screen drift `vx`/`vy`),
  `stream` (breath pulled from one mouth into another), `dunn_face` (first person: `inhale`, `smile` stretches the head with it,
  `exhale` = fog rolling out over the bottom of the lens), `nico_c` (Nico with `hl`/`hr` so `hl_at`/`hr_at` work), `nico_lights`.
- Sfx (`audio/sfx_carol.py`): `wewish` = 'We Wish You a Merry Christmas' (traditional, public domain) on a soft 'oo' by a small choir
  (`cut` = every voice stops dead at once, `hum` = one old man humming, `muffle`, `gain_fall`), `breathin`, `exhale_fog`.
- `engine/sets_motel.py`, set `motel`: room 6 of the Pinecrest Motel, the dark bathroom and the frozen empty room 7 in one 3D world
  (free camera). Room 6 (x -2.2..2.2, z 0..6.4): two beds with the headboards on the right wall; Dad is drawn by the set (`dad` =
  {"snore"}) and so is Nico (`nico` = {"mode": sleep / sit / pov / none, `eyes`, `tight`, `up`, `face`}). Connecting door in the left
  wall (`cdoor`, `bolt` at `BOLT`, `frost` crystals creeping from the gap, `note` = {"k"} slides out under it, `slidephone` = {"k"}),
  bathroom door in the back wall (`bdoor`, darker as it opens; the camera can watch from inside the bathroom), `knocks` = {"cd", "bd",
  "hb": [shot seconds]} jolts a door or the headboard, `bfrost`, `lamp`, `curtain`. Room 7 = mirror of room 6 with the window open and
  snow on the carpet (the camera can lie at its carpet). Outside: numbered rooms, canopy, snowbanks, PINECREST sign with flickering
  VACANCY, wreaths, `storm`. `phone_pov` = {"x", "y", "s"}: the phone held in first person, the shot's `inset` on its screen.
  Sets `mnote` (the note in his hands) and `mpov` (from the pillow looking up; top layer `grab`, `frost`).
- `engine/chars_motel.py`: `robe` (2.4 m pale thing in a motel bathrobe with lapels, belt and PINECREST pocket; modes stand /
  crawl_front / rise, `bony_arm` with elbow and cuff), `robe_over`, `frozen` (frozen man in a snow-crusted parka, milky eyes, bare grey
  feet; modes stand / fold = folds in half until his head hangs upside down at the floor), `lhand`, `holding_hand`, `pov_hands`.
  Sfx `snore`, `paper` (`audio/sfx_motel.py`).
