# Safety

TideCore combines batteries that can deliver very high currents, PV arrays that cannot be
switched off in daylight, and work on or near water. The designs in this repository are
reference designs. Build and deploy them only if you are competent to do so, follow local
electrical and maritime regulations, and use your own judgement. The licences exclude all
warranty.

## Batteries

- **Fuse first.** Every battery positive has a fuse on the post or within 150 mm, sized for the
  cable. Fit the fuse last when building and remove it first when working on the system.
- **Short circuits.** A 12 V 7 Ah SLA can source hundreds of amps; a LiFePO4 bank, thousands.
  Use insulated tools, remove rings and watches, and cover terminals.
- **Charging.** Use the charge profile for the chemistry (SLA: SEALED/AGM; LiFePO4: absorption
  14.2 V per 12.8 V block, no equalisation). Never charge LiFePO4 below 0 °C unless the BMS
  allows it.
- **SLA** can vent hydrogen when overcharged: charge in a ventilated space.
- **LiFePO4** banks need a BMS with over-current, over/under-voltage and temperature
  protection. Do not bypass it.
- **Transport** of lithium batteries is regulated; follow the carrier's rules.

## DC and PV

- A PV array is live whenever light falls on it. Cover the panels or open the PV breaker before
  touching PV wiring, and treat both conductors as live.
- Use breakers, fuses and switches **rated for DC** at the system voltage. AC-rated parts can
  fail to break a DC arc.
- Strings for 24 V and 48 V systems can exceed 60 V DC. Above that, wiring must be done by a
  qualified person.

## Pods and pressure

- Vacuum-test every pod before every immersion, using the enclosure maker's procedure.
- Never open a pod that has flooded while it is powered. Isolate the tether at the surface
  breaker first.
- Treat a pod recovered from depth as possibly pressurised from gas build-up; vent it slowly.

## Work at sea

- Never work alone on the water. Wear a lifejacket. Check the weather and set limits for wind
  and waves before going out.
- Get written permission from the port or maritime authority for any moored deployment, and mark
  the buoy as they require.
- Lift heavy items with proper equipment; a battery bank and pod can weigh far more than they
  look.

## Corrosion and bonding

- The DC system floats. Bond metal parts, anodes and the mast together, and keep the removable
  bond link (LK1) for insulation testing.
- Use tinned marine-grade copper, adhesive-lined heat-shrink, and sealed connectors.

## Reporting a safety problem

If you find a design error that could cause harm, report it as described in
[`SECURITY.md`](../SECURITY.md). Safety reports are handled with the same priority as security
reports.
