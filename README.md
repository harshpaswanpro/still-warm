# Still warm

> **How do you get steam all night from hot pebbles?** Running six towers as a chain covers 92% of the night. Running them together covers 78%.

A heat battery can be a tall bed of ceramic pebbles. A kiln heats it by day. At night, air blown through the bed makes steam. The bed cools from one end, so near the end of the night it still holds heat, but the air comes out too cool to make steam. This project simulates six such beds and three ways to run them.

**[Open the plant](https://harshpaswanpro.github.io/still-warm/)**

![A works yard at night: six steel towers of glowing pebbles, moving air shown as beads of light, and a steam drum.](assets/yard.jpg)

Run one night yourself. Open one tower, or two in the order you choose, and watch the air temperature, the glow climbing up the pebbles and the boiler that helps when the air is too cool.

![Later that night: some towers are dark and the last ones still glow.](assets/late.jpg)

## What it found

Six modules, the same kiln heat, the same night batches. Average of 28 simulated days:

| How modules are run | Night steam from the battery | Fan power |
|---|---|---|
| All together | 78% | 2 kWh a day |
| One after another | 70% | 49 kWh a day |
| In a chain of two | 92% | 99 kWh a day |

- **In a chain, a nearly empty module warms the air first and the next, hotter one finishes the job.** The last lukewarm heat gets used. Charging works the same way: the second module catches what the first lets through.
- **Six modules in a chain do the work of seven run together** (92% against 91%).
- **It is not free.** The chain gains about 800 kWh of heat a day and costs about 100 kWh of fan power, plus extra valves.
- **With eight modules, the difference is gone.** The battery is then large enough for the whole night, and a chain only costs fan power.
- **The hotter the steam has to be, the more a chain helps.** If the air must be at least 320 °C, running all together covers 67% and a chain 88%.

![Night steam covered, by number of modules](assets/modules.png)

## How it works

- `src/bed/model.py` cuts each module into 30 slices. Every minute, air passes the slices in turn and swaps heat with the pebbles (the Schumann model of a packed bed). Heat transfer grows with air speed to the power 0.6.
- A kiln gives hot gas at 450 °C from 08:00 to 18:00. Four batches need steam between 19:00 and 06:30. Both change a little from day to day.
- A module or chain is used until its air falls below 250 °C, the coolest air that can still make the steam. The boiler makes the rest.
- `web/` runs the same model in the browser, in a 3D works yard made in code with three.js (`yard.js`). A test checks that it matches Python, and others check that no heat appears from nowhere.

```
pip install -e ".[dev]"
python -m bed          # writes reports/, assets/modules.png and web/data.json
pytest -q
npm install && npm run build
```

## Limits

Everything is made up (`config.yml`): the kiln, the batches, the module size and the heat transfer. I had no company data, so the numbers compare ways to run a battery and do not describe any real product. The model leaves out heat spreading along the bed while the air stands still, uneven flow, dust, and the cost of valves. A chain also depends on two modules at once. A real check would start with temperature readings along one bed during a full discharge.

A practice project by Harsh Paswan. Not connected to any company.

**[See all my projects](https://harshpaswanpro.github.io/)** in one room.
