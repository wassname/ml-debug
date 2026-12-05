# Debugging: The 9 Indispensable Rules — the Remember summaries

David J. Agans

> Source: the "Remember" section of chapters 5, 7 and 11, verbatim from a user-supplied EPUB, extracted with `w3m -dump` by `convert_agans.py`. Each `Images` token stands where the book has a graphic, and the chapter's trailing permission line for its figures is omitted. The war stories before each summary are not copied; Agans tells one of them himself in [his condensed version of the book](../full/debugging/agans_debugging_primer_2003.md).

> Bibliographic record: *Debugging: The 9 Indispensable Rules for Finding Even the Most Elusive Software and Hardware Problems*, David J. Agans, AMACOM, 2002, ISBN 978-0-8144-2678-4 (ebook). EPUB SHA-256: `ce3b6c92a7f263d0027b3b2d42c3061d06e8083d8a73de3a1f5eb523756699e4`.

## Chapter 5: Quit Thinking and Look

Remember

Quit Thinking and Look

You can think up thousands of possible reasons for a failure. You can see only the actual cause.

Images See the failure. The senior engineer saw the real failure and was able to find the cause. The junior guys thought they knew what the failure was and fixed something that wasn’t broken.

Images See the details. Don’t stop when you hear the pump. Go down to the basement and find out which pump.

Images Build instrumentation in. Use source code debuggers, debug logs, status messages, flashing lights, and rotten egg odors.

Images Add instrumentation on. Use analyzers, scopes, meters, metal detectors, electrocardiography machines, and soap bubbles.

Images Don’t be afraid to dive in. So it’s production software. It’s broken, and you’ll have to open it up to fix it.

Images Watch out for Heisenberg. Don’t let your instruments overwhelm your system.

Images Guess only to focus the search. Go ahead and guess that the memory timing is bad, but look at it before you build a timing fixer.

## Chapter 7: Change One Thing at a Time

Remember

Change One Thing at a Time

You need some predictability in your life. Remove the changes that didn’t do what you expected. They probably did something you didn’t expect.

Images Isolate the key factor. Don’t change the watering schedule if you’re looking for the effect of the sunlight.

Images Grab the brass bar with both hands. If you try to fix the nuke without knowing what’s wrong first, you may have an underwater Chernobyl on your hands.

Images Change one test at a time. I knew my VGA capture phase was broken because nothing else was changing.

Images Compare it with a good one. If the bad ones all have something that the good ones don’t, you’re onto the problem.

Images Determine what you changed since the last time it worked. My friend had changed the cartridge on the turntable, so that was a good place to start.

## Chapter 11: If You Didn't Fix It, It Ain't Fixed

Remember

If You Didn’t Fix It, It Ain’t Fixed

And now that you have all these techniques, there’s no excuse for leaving it unfixed.

Images Check that it’s really fixed. Don’t assume that it was the wires and send that dirty fuel filter back onto the road.

Images Check that it’s really your fix that fixed it. “Wubba!” might not be the thing that did the trick.

Images Know that it never just goes away by itself. Make it come back by using the original Make It Fail methods. If you have to ship it, ship it with a trap to catch it when it happens in the field.

Images Fix the cause. Tear out the useless eight-track deck before you burn out another transformer.

Images Fix the process. Don’t settle for just cleaning up the oil. Fix the way you design machines.
