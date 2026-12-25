# Still warm

A heat battery can be a tall bed of ceramic pebbles. A kiln heats it by day. At night, air blown through the bed makes steam. The bed cools from one end, so near the end of the night it still holds heat, but the air comes out too cool to make steam. This project simulates six such beds and three ways to run them.

**[Open the plant](https://harshpaswanpro.github.io/still-warm/)**

![Six glass modules of hot pebbles at night, with a kiln, a steam generator, a boiler and batch vessels.](assets/bed.png)

## What it found

Six modules, the same kiln heat, the same night batches. Average of 28 simulated days:

| How modules are run | Night steam from the battery | Fan power |
|---|---|---|
| All together | 78% | 46 kWh a day |
| One after another | 70% | 1,089 kWh a day |
| In a chain of two | 92% | 2,222 kWh a day |

- **In a chain, a nearly empty module warms the air first and the next, hotter one finishes the job.** The last lukewarm heat gets used. Charging works the same way: the second module catches what the first lets through.
- **In a tall, thin bed it is not worth it.** The chain gains about 800 kWh of heat a day, but the fan needs about 2,200 kWh more, because all the air is pushed through 6 m of pebbles twice.
- **The shape of the bed decides.** Put the same pebbles in a bed 2.1 m wide and 2.1 m tall, and the extra fan power falls to 86 kWh a day.
- **Six modules in a chain give about the same steam as seven run together** (92% against 91%).
- **With eight modules, the difference is gone.** The battery is then large enough for the whole night, and a chain gains nothing.
- **The hotter the steam has to be, the more a chain helps.** If the air must be at least 320 °C, running all together covers 67% and a chain 88%.

![Night steam covered, by number of modules](assets/modules.png)

## Correction, 25 December 2026

The first version used a guessed fan power of 3 kW for each module. It showed 99 kWh a day for a chain and concluded that the chain was worth it. I then calculated the pressure drop with the Ergun equation. For a bed 1.2 m wide and 6.1 m tall with 5 cm pebbles, one module needs 67 kW. The steam results did not change, but the conclusion did.

## How it works

- `src/bed/model.py` cuts each module into 30 slices. Every minute, air passes the slices in turn and swaps heat with the pebbles (the Schumann model of a packed bed). Heat transfer grows with air speed to the power 0.6.
- Fan power comes from the Ergun equation, using the width and height of the bed and the size of the pebbles.
- A kiln gives hot gas at 450 °C from 08:00 to 18:00. Four batches need steam between 19:00 and 06:30. Both change a little from day to day.
- A module or chain is used until its air falls below 250 °C, the coolest air that can still make the steam. The boiler makes the rest.
- `web/` runs the same model in the browser. A test checks that it matches Python, and others check that no heat appears from nowhere.

```
pip install -e ".[dev]"
python -m bed          # writes reports/, assets/modules.png and web/data.json
pytest -q
npm install && npm run build
```

## Limits

Everything is made up (`config.yml`): the kiln, the batches, the module size and the heat transfer. Heat transfer is a fixed, careful guess, and a real bed of this size would probably do a little better in every way of running it. I had no company data, so the numbers compare ways to run a battery and do not describe any real product. The model leaves out heat spreading along the bed while the air stands still, uneven flow, dust, and the cost of valves. A chain also depends on two modules at once. A real check would start with temperature readings along one bed during a full discharge.

A practice project by Harsh Paswan. Not connected to any company.
