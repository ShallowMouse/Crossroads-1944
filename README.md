# Rendezvous With Destiny

A first-person war simulator: the 101st Airborne at the Carentan junction, 12 to 13 June 1944. Windows, Godot 4.7.

* `game`, `fps`: the mission itself (soldiers, town, damage, wounds, sound)
* `gdc`: runs the mission beside the picture; spoken orders are in `gdc/orders.js` and `gdc/ear`
* `gdp`: the Godot project (picture, menus, controls, updates)
* `Installer`, `build`: packing. Every push to `main` builds an installer and publishes it to Crossroads-1944-Releases, where the game finds its updates.

The publishing step needs a `RELEASES_TOKEN` secret that can write to Crossroads-1944-Releases.
