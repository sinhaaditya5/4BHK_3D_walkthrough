# Dream House, Patna: 3D Walkthrough

A to-scale 3D walkthrough of a 4 BHK flat in Patna, built from its floor plan and room reference images.

- **Live:** https://4bhk-3d-walkthrough.kraditya9241.workers.dev
- **Blender build:** see [`blender/README.md`](blender/README.md) and the four phase plans in [`docs/blender/`](docs/blender/)

## Folder layout

```
source/            inputs (read-only): the floor plan, notes.md, reference images per room
  floor_plan.png
  notes.md           ceiling, door height, city, north, door swings
  references/<room>/ reference images (kitchen_and_dining, living_room, …)
site/index.html    the built walkthrough: one self-contained file (this is what goes live)
web/               source of site/index.html (Three.js + esbuild)
blender/           Blender scripts (run headless with blender/run.sh)
  lib/               shared helpers (Cycles on Metal GPU, paths, units)
  scripts/           one-off scripts (test_cube.py)
  rooms/             one furniture script per room (Phase 1+)
docs/              ASSUMPTIONS.md and the Blender phase plans
out/               renders and generated files (out/test.png, out/pairs/, …)
```

## The web walkthrough

`site/index.html` is **one self-contained file**. Three.js, every texture and the whole home are inside it. It needs no server and no internet.

## Sending it to a client

- Send just **`site/index.html`** (WhatsApp as a document, email, Google Drive, AirDrop), or put it on any web host.
- The client sees a welcome screen: **Dream House · Patna · 4 BHK residence**, with three buttons: **Start tour**, **Walk freely** and **Dollhouse**.
- **Contact Aditya · 92415 51201** is on the welcome screen, in the toolbar (✆ Contact; on phones it is in the ☰ menu) and at the end of the tour. It opens a card with **Call** (dials +91 92415 51201) and **WhatsApp** buttons.
- Your name and phone number are written into the file, so anyone you send it to can see them.

## How to open

- **Laptop:** double-click `site/index.html`. It opens in Chrome, Edge, Safari or Firefox and takes a few seconds to build the home.
- **Phone:** send the file to the phone (AirDrop, WhatsApp document, Google Drive) and open it in Safari or Chrome. You can also put it on any web host.
- **Requirements:** a browser with WebGL 2 (any phone or laptop from about 2017 onward). If 3D is unavailable, the page says so.

## Controls

| Action | Laptop | Phone |
|---|---|---|
| Walk | W A S D or arrow keys (Shift = faster, Q / E = turn) | Hold **▲ Hold to walk** (walks where you look); hold **▼** to step back |
| Look around | Drag with the mouse, or **🖱 Look** for game-style mouse-look (Esc to leave) | Drag with one finger |
| Open / close a door, drawer, wardrobe, shutter or the sliding door | Click it (a hint appears when you hover) | Tap it |
| Go somewhere | Click the minimap, or use **Jump to room** | Tap the minimap, or ☰ → Jump to room |
| Hide the interface for screenshots | **H** or *Hide UI* | ☰ → Hide UI |
| Contact Aditya | ✆ Contact in the toolbar | ☰ → ✆ Contact |
| Dollhouse zoom | Mouse wheel | Pinch with two fingers |

Walls, furniture and closed doors stop you. You can walk up the stair to the upper landing.

## What is built

- **The home, to scale from the floor plan.** It has 16 spaces: living, kitchen & dining, utility, master bedroom, walk-in closet, master toilet, lobby, common toilet, kids' room, arch corridor, storage niche, gaming room, balcony, guest bedroom, guest toilet, and the shared main-entry stair hall.
  - Every wall, door and opening is in its drawn position, and every door swings the way the plan shows.
  - Ceilings are 10' and doors 7'. The 25" beam is included.
  - The plan's labels disagree in a few places. Each one, and how it was resolved, is listed in **[docs/ASSUMPTIONS.md](docs/ASSUMPTIONS.md)**.
- **Looks taken from your reference images, room by room.**
  - **Living room:** TV wall with a black-marble panel, gold ring chandelier and two fans, arches at both ends.
  - **Kitchen & dining:** greige kitchen with lit glass cabinets, amber pendants over the table.
  - **Master bedroom:** channel headboard with fluted panels and floral wall, oval mirrors.
  - **Walk-in closet:** walnut and glass wardrobes, lit mirror, island.
  - **Toilets:** leaf-tile showers, wall-hung WCs, backlit mirrors.
  - **Kids' room:** blue grid wall, space wallpaper, pink bed, painted sliding wardrobe, cloud ceiling.
  - **Guest bedroom:** rust-marble TV wall, arched mirror.
  - **Gaming room:** RGB desk setup, bean bag, sliding door to the balcony.
- **About 90 clickable items:** all room doors, the main door, the balcony slider, the storage shutters, wardrobes, cabinets and drawers.
- **Minimap:** shows where you are and which way you face, with room names and a north arrow. Click it to teleport; ⤢ makes it bigger.
- **Jump to room:** one **saved view per room**, framed from the same angle as that room's reference image, ready for screenshots.
- **Dollhouse:** a top-down view with the roof off and clickable room labels. Drag to rotate and scroll or pinch to zoom. Click a room to walk into it.
- **Guided tour:** visits all 16 spaces, showing each room's name and size, and ends in the dollhouse.
- **Time of day:** the **real sun for Patna** on any date (☀ slider and date picker, "Now" = current Patna time), with shadows through the windows.
  - Lamps switch on automatically at dusk.
  - The 💡 button cycles Auto / On / Off.
- **Smoothness:**
  - Geometry is merged to keep draw calls low.
  - The shadow map is only redrawn when the sun moves.
  - On phones the shadow and texture sizes are smaller, and only the nearest few lamps cast light.
  - Resolution drops automatically if the frame rate falls.

## What was tested

These tests ran in headless Chrome (software rendering):

- **Screenshots:** a screenshot of every room, in daylight (10:30 AM) and in the evening (7:30 PM), plus the dollhouse. I checked each one against its reference images and fixed what was wrong.
- **Desktop interaction:** start screen, clicking the main door, walking with W, Jump to room, minimap teleport, tour, dollhouse and the time slider.
- **Phone walk-through** at 390×844 with real touch input (swipe to turn, hold ▲ to walk, tap doors):
  - All 10 doors opened by tapping, including the main door and the balcony slider.
  - All 16 spaces were reached, including climbing the stair to the upper landing and back.
  - Every saved view was checked in portrait.
  - Also tested: ▼ walk back, minimap teleport, dollhouse pinch zoom and tapping room labels, the full tour, and the tour-end Contact button.
  - Bugs found and fixed:
    - The balcony slider couldn't be tapped from inside the gaming room.
    - The dollhouse hint covered the tour-end Contact button.
    - A one-frame blank flash happened when the resolution adapted.
- **Built-in self-test:** walks a route through **every door and room**, up the stair to the upper landing and back down, then does **5 minutes of random walking** while opening and closing doors.
  - Result: 80/80 waypoints reached and 16/16 spaces visited.
  - No stuck spots, no wall clipping, no escapes outside the home, no errors.
  - To re-run it, open the browser console and type `WT.selfTest()`.
- **Sun times** checked for Patna: 6 Dec sunrise 6:22, sunset 16:59.

## What is still open

- **Real-device speed has not been measured.** The tests ran in software rendering, which is much slower than a real GPU. The adaptive resolution should keep phones smooth, but please tell me if your phone stutters.
- **Assumed sizes to confirm:**
  - the small label conflicts listed in docs/ASSUMPTIONS.md (for example the living room at 15'-11" vs the 16'-2" label)
  - the measured, unlabelled sizes (closet, utility depth, stair-hall width)
  - the shallow stair landing
- **Window positions to confirm.** The windows you approved (master, kids, kitchen, living, toilet vents) are placed where they suit the furniture. Tell me if any wall position differs from the real flat.
- **Not modelled:**
  - the floor above the stair
  - the building's other flats
  - real surroundings (trees and buildings are generic)
- **Simplified, not photo-real:**
  - Furniture is modelled from simple shapes and procedural textures, so it matches the references in layout, colour and material rather than photo detail.
  - Mirrors reflect a generic room, not the actual room.
  - Light bounce is approximated.

## Editing / rebuilding

The source is in `web/`:

- `plan.js` holds every wall, door and window.
- `rooms.js` holds the furniture.
- `views.js` holds the saved views.

To rebuild `site/index.html`:

```
cd web
npm install
node build.mjs
```

To publish the rebuilt page:

```
npx wrangler deploy        # uses wrangler.jsonc (serves site/)
```
