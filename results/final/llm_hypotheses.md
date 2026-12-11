# What the LLMs thought: example hypotheses

On each move the LLM holds up to 3 hypotheses, picks one to test, and predicts
where its action will change the grid. The code checks every prediction against
what the move actually did (confirmed / refuted). Shown below: the tested
hypothesis as W (world rules), G (goal), P (prediction), C (confidence), and the
verdict on each active hypothesis. Examples are the first, middle and last move
of one run per game, unedited.

# Claude Haiku 5.5

- Final hypothesis states the goal as unknown in 6 of 15 runs.
- Final confidence ranges from 0.3 to 0.8 (mean 0.50).

## Claude Haiku 5.5: cn04 (seed 1, levels completed 0)

**Move 1: ACTION4** (tested H1; active: H1 confirmed, H2 refuted)
- W (rules): A movable player object exists; directional actions (ACTION1-4) move it, so the grid changes.
- G (goal): Unknown; probably move a piece to a target region to complete each level.
- P (prediction): predicts a change
- C (confidence): 0.4

**Move 41: ACTION4** (tested H47; active: H41 confirmed, H47 confirmed, H50 confirmed)
- W (rules): The 'a' background is static. Directional inputs move the selected colored piece by one cell, and vacated cells revert to 'a'. ACTION5 changes which piece is selected.
- G (goal): Slide the 0-block onto the e-shaped target outline.
- P (prediction): predicts a change
- C (confidence): 0.35

**Move 81: ACTION3** (tested H1; active: H1 not checked, H2 not checked, H3 not checked)
- W (rules): ACTION1-4 scroll or shift the whole view, so most moves change a large area rather than moving one object.
- G (goal): Find the action that brings the colored shapes into a target arrangement.
- P (prediction): predicts a change
- C (confidence): 0.35

## Claude Haiku 5.5: ft09 (seed 1, levels completed 0)

**Move 1: ACTION6** (tested H1; active: H1 refuted)
- W (rules): Clicking a cell changes only that cell's color (or a small block around it).
- G (goal): Unknown; likely to complete levels by reaching some pattern. Need to learn what clicks do.
- P (prediction): predicts a change in rows 4-4, cols 8-8
- C (confidence): 0.4

**Move 41: ACTION6** (tested H50; active: H50 refuted)
- W (rules): Clicking a cell recolours a block-sized patch (roughly 6x6 or 6x2 regions) that contains it. Clicks on background 5 cells and some other cells do nothing. Earlier 9-cell clicks were inconsistent, so the trigger is still unclear.
- G (goal): Recolour patches until the level's target pattern is reached.
- P (prediction): predicts a change in rows 2-7, cols 52-57
- C (confidence): 0.3

**Move 81: ACTION6** (tested H20; active: H20 not checked, H21 not checked)
- W (rules): Clicking (36,44) previously produced a repeatable 38-cell change that spread leftward by 2 columns per click; clicks on other blocks (5,3), (5,2), (14,12) did nothing, so the effect may be tied to specific cells or to a sequence rather than to any non-5 block.
- G (goal): Find the click sequence or target cells that transform the board to complete each level.
- P (prediction): predicts a change in rows 44-63, cols 12-41
- C (confidence): 0.3

## Claude Haiku 5.5: ls20 (seed 1, levels completed 0)

**Move 1: ACTION4** (tested H1; active: H1 confirmed, H2 refuted, H3 refuted)
- W (rules): Actions move a player-like cell (color 0 or a distinct marker) around the grid; the grid is a maze of colored regions with walls of certain colors.
- G (goal): Reach a target region (e.g. the small colored patterns) to complete a level.
- P (prediction): predicts a change in rows 0-63, cols 0-63
- C (confidence): 0.3

**Move 41: ACTION1** (tested H1; active: H1 confirmed, H2 refuted)
- W (rules): ACTION1 advances a 2-row cursor one column right along rows 61-62, repainting that column's 2 cells each press. Confirmed through col 52. The row now ends in 'bb' near cols 53-54, so this tests whether the cursor keeps repainting across those cells.
- G (goal): Unknown. Possibly paint or align the bottom strip to match a target pattern elsewhere.
- P (prediction): predicts a change in rows 61-62, cols 53-53
- C (confidence): 0.7

**Move 81: ACTION4** (tested H1; active: H1 not checked, H2 not checked)
- W (rules): The 'b' bar in rows 61-62 slides one cell right per ACTION4. Its left column reverts to background 3 and the cell past its right edge becomes 'b'. The 8/5 pattern to its right may be a target or a blocker.
- G (goal): Slide the bar onto the 8 cells so the level completes.
- P (prediction): predicts a change in rows 61-62, cols 50-55
- C (confidence): 0.7

## Claude Haiku 5.5: r11l (seed 1, levels completed 0)

**Move 1: ACTION6** (tested H1; active: H1 confirmed)
- W (rules): Clicking a cell changes only that cell or a small connected patch of same-colored cells around it.
- G (goal): Unknown; likely to clear levels by matching a target pattern, such as the small colored shapes on the grid.
- P (prediction): predicts a change in rows 47-47, cols 17-17
- C (confidence): 0.4

**Move 41: ACTION6** (tested H30; active: H30 refuted, H31 refuted)
- W (rules): A click recolours the whole 4-connected same-colour region containing the clicked cell. The clicked cell at (x=62,y=63) is in the large '2' region on the bottom-right, so that region should change while the '5' areas stay the same.
- G (goal): Unknown; probably reshape colour regions to match a hidden target pattern.
- P (prediction): predicts a change in rows 48-63, cols 40-63
- C (confidence): 0.5

**Move 81: ACTION6** (tested H8; active: H8 not checked, H9 not checked)
- W (rules): A click flood-fills the connected region of same-colored cells containing the clicked cell, recoloring the whole region. Earlier large changes (e.g., 100 cells from one click) fit this.
- G (goal): Unknown; probably recolor regions until a hidden target pattern is matched.
- P (prediction): predicts a change
- C (confidence): 0.5

## Claude Haiku 5.5: vc33 (seed 1, levels completed 0)

**Move 1: ACTION6** (tested H1; active: H1 refuted, H2 refuted, H3 refuted)
- W (rules): Clicking a cell changes the color of that cell or its region; the grid has distinct colored regions that may be targets.
- G (goal): Reach some target configuration (unknown) to complete levels.
- P (prediction): predicts a change in rows 0-0, cols 0-0
- C (confidence): 0.4

**Move 41: ACTION6** (tested H9; active: H9 confirmed, H25 confirmed)
- W (rules): Row 0 acts as a progress bar: each click repaints the next unpainted cell leftward along row 0, regardless of click position. Col 12 should change next.
- G (goal): Keep clicking to repaint row 0 leftward, which should eventually complete levels.
- P (prediction): predicts a change in rows 0-0, cols 12-12
- C (confidence): 0.6

**Move 81: ACTION6** (tested H30; active: H30 not checked, H42 not checked)
- W (rules): Click position is irrelevant. Each click converts the next unconverted cell in row 0, moving leftward from the frontier. The last click changed col 27, so col 26 should change next.
- G (goal): Convert all of row 0 to 7 (or another target color) to finish the level.
- P (prediction): predicts a change in rows 0-0, cols 26-26
- C (confidence): 0.6

# Claude Sonnet 5.5

- Final hypothesis states the goal as unknown in 0 of 15 runs.
- Final confidence ranges from 0.25 to 0.55 (mean 0.39).

## Claude Sonnet 5.5: cn04 (seed 1, levels completed 0)

**Move 1: ACTION1** (tested H1; active: H1 confirmed, H2 refuted)
- W (rules): ACTION1 moves a controllable object (possibly the 0-shape or the 8 blocks) up; the grid will change
- G (goal): Move the shapes to match or overlap a target pattern (the e-shape)
- P (prediction): predicts a change in rows 11-28, cols 11-26
- C (confidence): 0.4

**Move 41: ACTION2** (tested H1; active: H1 confirmed, H3 confirmed)
- W (rules): Arrow actions move the 0-figure by 3 cells per press, alternating between two walking poses. The 8 cells are the figure's trail or a target.
- G (goal): Move the figure to cover or reach the 8 cells.
- P (prediction): predicts a change in rows 23-55, cols 35-58
- C (confidence): 0.4

**Move 81: ACTION4** (tested H1; active: H1 not checked, H3 not checked)
- W (rules): Arrow actions move the 0-figure 3 cells per move. The e-shaped figure is a fixed target.
- G (goal): Move the 0-figure onto the e-shaped figure.
- P (prediction): predicts a change in rows 0-34, cols 20-37
- C (confidence): 0.5

## Claude Sonnet 5.5: ft09 (seed 1, levels completed 0)

**Move 1: ACTION6** (tested H1; active: H1 refuted, H2 confirmed)
- W (rules): Clicking a tile toggles its color between 9 and 8 (or cycles it).
- G (goal): Make the tile grid match the target pattern shown in the lower-right panel.
- P (prediction): predicts a change in rows 2-7, cols 4-9
- C (confidence): 0.3

**Move 41: ACTION6** (tested H10; active: H10 confirmed)
- W (rules): Each 6x6 cell of the bottom-right board toggles between 9 and 8 when clicked. The center P (2x2 cells) is the target key: 2 means that cell should be 9 and 0 means 8. The other boards confirm this, since their 9/8 layouts match their P patterns. The P here is 0 2 2 / 0 8 0 / 0 2 2, so the board must become 8 9 9 / 8 P 8 / 8 9 9. Toggling (0,0), (0,1), (2,0) and (2,1) is needed. Each click that cha
- G (goal): Toggle the four cells so the board matches the P-encoded pattern.
- P (prediction): predicts a change in rows 36-63, cols 36-41
- C (confidence): 0.6

**Move 81: ACTION6** (tested H6; active: H6 not checked)
- W (rules): The lower-left panel has its own interactive blocks; clicking its centre icon changes it. The lower-right panel's centre cell is inert, and the border frame shifts when its other blocks are clicked.
- G (goal): Make the lower panels match the top reference panels.
- P (prediction): predicts a change in rows 36-57, cols 4-27
- C (confidence): 0.3

## Claude Sonnet 5.5: ls20 (seed 1, levels completed 0)

**Move 1: ACTION4** (tested H1; active: H1 refuted)
- W (rules): Simple moves shift a controllable object (maybe the small 1/0 pattern at rows 31-33, cols 20-22) through the maze-like corridor of 3s
- G (goal): Navigate the object along the corridor to the target (the 9/c block near the bottom or the 9 pattern at top)
- P (prediction): predicts a change in rows 28-36, cols 15-30
- C (confidence): 0.4

**Move 41: ACTION3** (tested H1; active: H1 confirmed, H2 confirmed)
- W (rules): ACTION3 moves the c/9 block left by 5 columns along the corridor in rows 25-29. The bottom bar is a move counter.
- G (goal): Bring the block to the 0/1 marker near cols 19-22, rows 31-33.
- P (prediction): predicts a change in rows 25-62, cols 29-53
- C (confidence): 0.5

**Move 81: ACTION1** (tested H2; active: H2 not checked, H3 not checked)
- W (rules): Each action moves the block one step. The block is now in the vertical corridor under the box, so ACTION1 moves it further up toward the box.
- G (goal): Move the block up into the box with the 9-pattern.
- P (prediction): predicts a change in rows 8-62, cols 29-46
- C (confidence): 0.55

## Claude Sonnet 5.5: r11l (seed 1, levels completed 1)

**Move 1: ACTION6** (tested H1; active: H1 refuted)
- W (rules): Clicking a cell changes it or an object near it; the objects (f-pattern, 0-blob with f, f-blob with 6, 3-blob with f) are interactive
- G (goal): Connect or align the special objects (lines of 1 link them) to complete the level
- P (prediction): predicts a change in rows 34-38, cols 3-10
- C (confidence): 0.3

**Move 41: ACTION6** (tested H3; active: H1 confirmed, H3 refuted)
- W (rules): Clicking on an object (the 'c' cross, the ring, or the pattern) changes or moves it; clicks on empty cells only advance the scene.
- G (goal): Align the objects with their targets.
- P (prediction): predicts a change in rows 7-54, cols 40-58
- C (confidence): 0.3

**Move 81: ACTION6** (tested H3; active: H1 not checked, H3 not checked)
- W (rules): Clicking the center (6) of a ring or sprite changes the structure more than clicking a blank cell does.
- G (goal): Place the sprites onto the matching ring targets.
- P (prediction): predicts a change in rows 40-50, cols 44-56
- C (confidence): 0.25

## Claude Sonnet 5.5: vc33 (seed 1, levels completed 1)

**Move 1: ACTION6** (tested H1; active: H1 refuted)
- W (rules): Clicking a cell changes or toggles something at that cell, possibly the odd colored objects (9, b, 4 patches).
- G (goal): Unknown; probably match or move the colored patches into a target location.
- P (prediction): predicts a change in rows 44-49, cols 46-51
- C (confidence): 0.3

**Move 41: ACTION6** (tested H12; active: H3 confirmed, H12 confirmed)
- W (rules): The upper 9 patch (rows 24-27) and the lower 9 patch (rows 32-35) move the b bar in opposite directions.
- G (goal): Get the b bar to columns 58-59 to match the target.
- P (prediction): predicts a change in rows 0-63, cols 13-63
- C (confidence): 0.35

**Move 81: ACTION6** (tested H51; active: H51 not checked, H52 not checked)
- W (rules): The 9999 blocks at cols 0-3 are buttons. Clicking one shifts the 5-bands or the e block in the row-40 band, and each click shortens the row-0 bar, which acts as a move budget.
- G (goal): Align the e block in the row-40 band with the e piece at rows 52-57, cols 12-13.
- P (prediction): predicts a change in rows 0-63, cols 0-63
- C (confidence): 0.4
