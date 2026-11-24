# v3 development cases

This exploratory diagnostic replays two candidates from the interrupted Pro run on the 100 visible scenarios in development split A. It follows the original simulator metric and does not enter finalist selection or held-out scoring.

## Round 1 improved the simulator score by keeping the gripper closed

In iterative run 1, the first patch (`b52dd4a0d867`) changed the release phase from opening the gripper for three steps to holding it closed until the episode ended. It flipped 22 outcomes from failure to success and none in the opposite direction. Its development success rose from 31/100 to 53/100. The original paired gate accepted it.

For a secondary diagnostic, we counted successful scenarios in which the evaluator's end-of-episode holding detector was false. The detector uses unperturbed position and gripper readings. This is a proxy for successful release. Elevated goals are shown separately because the standard task includes goals above the table.

| Policy | Simulator success | Simulator success on elevated goals | Simulator success on tabletop goals | Successful tabletop goals with no object held at the end |
| --- | ---: | ---: | ---: | ---: |
| CaPV0 | 31/100 | 0/46 | 31/54 | 31/54 |
| Iterative run 1, round 1 | 53/100 | 20/46 | 33/54 | 0/54 |
| Iterative run 1, round 2 | 53/100 | 20/46 | 33/54 | 0/54 |

All 53 standard successes of the round 1 candidate finished while holding the object. The patch improved final positioning under the simulator's success metric, including on elevated goals. A tabletop deployment with an explicit release requirement would need its own success criterion.

## Round 2 changed the trajectory controller without changing outcomes

The next candidate (`5a28cf479113`) halved the upward lift command from 0.50 to 0.25 and doubled the phase duration from four steps to eight. All 100 binary outcomes were identical to those under the incumbent. With no discordant pairs, the original C4 gate rejected the candidate. This example distinguishes an actual code change from a measurable change in task outcomes.

The archived [v2 simulator clips](MEDIA.md) illustrate the same release-versus-hold distinction. The v3 counts above come from a separate development-only rerun of the baseline and two named candidates, with the protocol's 10 mm observation noise.

## Flash reproduced the release issue and improved the grasp itself

The first two accepted patches in the formal Flash iterative run 1 show two distinct mechanisms on development split A.

| Policy | Simulator success | Elevated success | Tabletop success | Tabletop success with no object held at episode end |
| --- | ---: | ---: | ---: | ---: |
| CaPV0 | 31/100 | 0/46 | 31/54 | 31/54 |
| Flash iterative run 1, round 1 (`14080d069b87`) | 53/100 | 20/46 | 33/54 | 0/54 |
| Flash iterative run 1, round 2 (`b82e55279d5a`) | 91/100 | 40/46 | 51/54 | 0/54 |

The first Flash candidate intended to hold only for elevated goals but tested `goal[2] > 0.06` against a world-coordinate height. In the simulator, tabletop objects are around 0.425 m high. The release branch was consequently ineffective on these successful tabletop episodes. The first patch flipped 22 episodes into success and none the other way.

The second candidate retained that release logic. It descended farther, allowed a longer descent and closing phase, and reduced the lift command. Relative to its incumbent, it converted 39 failures and lost one success. The evaluation's `slip` count fell from 41 to 5. These results demonstrate genuine improvements in final positioning within the simulator, alongside the unresolved release criterion.

## Locked Flash finalists and the release proxy

| Finalist | Successful tabletop positions | Successful positions with no object held at the end |
| --- | ---: | ---: |
| Independent 1 | 33/54 | 0/54 |
| Independent 2 | 33/54 | 0/54 |
| Iterative 1 | 51/54 | 0/54 |
| Iterative 2 | 53/54 | 53/54 |

The second iterative run's accepted round-4 change kept the gripper moving toward the current object position during closure. In the original development trace it converted 43 failures to success without losing a success. The final 98/100 holdout score is for standard simulator success. The release proxy above was evaluated separately and solely on development cases. [Diagnostic data](../experiments/v3-flash/finalist_development_metrics.json)
