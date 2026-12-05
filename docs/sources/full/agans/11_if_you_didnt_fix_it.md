# Debugging: The 9 Indispensable Rules — Chapter 11: If You Didn't Fix It, It Ain't Fixed

David J. Agans

> Source: complete chapter 11, verbatim from a user-supplied EPUB, extracted with `w3m -dump` by `convert_agans.py`. Images are omitted and appear as the word `Images`; figure captions and the book's own wording are kept.

> Bibliographic record: *Debugging: The 9 Indispensable Rules for Finding Even the Most Elusive Software and Hardware Problems*, David J. Agans, AMACOM, 2002, ISBN 978-0-8144-2678-4 (ebook). EPUB SHA-256: `ce3b6c92a7f263d0027b3b2d42c3061d06e8083d8a73de3a1f5eb523756699e4`.

---

chapter

11

If You Didn’t Fix It, It Ain’t Fixed

“It is stupidity rather than courage to refuse to recognize danger when it is close upon you.”

—SHERLOCK HOLMES, THE FINAL PROBLEM

War Story. I bought a used car just before I moved to the East Coast from northern California. As I made my way across, I passed through Los Angeles; there’s a steep, long hill leading into the foothills north of L.A., and I had to floor it to keep my speed up. But before I got to the top of the hill, the engine suddenly and completely died. I hit the clutch and coasted to a stop in the breakdown lane. I cursed and thought about what to do, and, for lack of any better idea, tried to start it again; when I turned the key, the engine started right up. I carefully nursed the car up the rest of the hill, expecting it to die again, but it didn’t.

Later in that trip, which was in late December, I was traveling north through West Virginia; it was a bitter-cold day, with very dry snow blowing, and I stopped at a little mountainside gas station to fill up. Soon thereafter, I was climbing a hill, and again the car stalled. I pulled over, remembering the L.A. incident, and turned the key, and the car started again. I finished climbing the hill and had no more trouble on the trip. Since I didn’t really trust the little mountain gas station, I thought maybe it was water in the fuel line (although that wouldn’t explain the L.A. problem). I added some Drygas and hoped the problem was gone.

It wasn’t. The car stalled again later that winter, on a completely flat road, traveling at highway speed. I pulled over, fumed, and immediately tried to start the car, but couldn’t. I fumed a while longer, then tried it again, and this time it started. I was able to drive to work, but I found that whenever I took the speed up above 45 or 50 miles per hour, after a little while the car would stall; then if I sat by the side of the road for a minute or two, it would start again.

Now, I’m not a mechanic, so I took the car to my local auto repair shop. They said, “It’s an electrical problem,” replaced some wires, and charged me $75. Of course, within a day the car stalled again. (I decided that just because you pay people $50 an hour doesn’t mean that they know how to debug something—another early lesson in my engineering career.)

I thought about the incidents. What was common to the situation was that I was flooring the accelerator, either because I was climbing a hill or because I was going fast. After the car stalled, if I waited a while, it would run again. I was familiar enough with engines to know that the engine burns fuel from the carburetor, which has a small reservoir of fuel, which is in turn fed by the gas tank, which is the big reservoir of fuel. I thought that if something restricted the flow of gas from the gas tank to the carburetor, I could easily drain the carburetor when I floored the gas pedal; then I’d have to wait a while for the slow flow of gas from the gas tank to refill the carburetor and let the engine run again (see Figure 11-1).

I then applied the “Get a Fresh View” rule and asked a crowd around the coffee machine at work, “What might constrict fuel flow from the gas tank to the carburetor?” And one of my more knowledgeable friends said, “Dirty fuel filter.” I bought a 50-cent fuel filter, replaced it myself, and solved the problem. Images

Figure 11-1. A Real Gas Miser.

Images

The auto repair shop had no idea whether it had fixed the problem. The mechanics there never made it fail and never tested to see that it didn’t fail after they fixed it. (They did keep the $75, though. But it was the last dime they got from me.)

Check That It’s Really Fixed

If you follow the “Make It Fail” rule, you’ll know how to prove that you’ve fixed the problem. Do it! Don’t assume that the fix works; test it. No matter how obvious the problem and the fix seem to be, you can’t be sure until you test it. You might be able to charge some young sucker seventy-five bucks, but he won’t be happy about it when it still fails.

Check That It’s Really Your Fix That Fixed It

When you think you’ve fixed an engineering design, take the fix out. Make sure it’s broken again. Put the fix back in. Make sure it’s fixed again. Until you’ve cycled from fixed to broken and back to fixed again, changing only the intended fix, you haven’t proved that you fixed it.

“And why not?” you might ask. Because often during debugging you change something that isn’t part of the official “fix”—a test sequence or a piece of software or hardware. Maybe just some random factor is different. This is okay if the change has no effect, but sometimes it actually fixes or hides the problem. You don’t realize that; you test your fix, and it works. Yay! You go home happy, but your fix had nothing to do with the problem’s going away. If you ship that fix to customers who don’t get the other changes, it will fail for them. And that’s bad.

If the system fails like it used to when you remove only the fix, then you can be pretty sure that the test sequence is right and the fix is indeed what made it work.

A Sesame Street episode has SuperGrover and Betty Lou struggling to turn on a computer. Grover says, “Hmm. Maybe if I hop up and down and say ‘Wubba!’ it’ll work.” While he hops up and down yelling “Wubba! Wubba! Wubba!” Betty Lou finds the ON button. She pushes it and the computer turns on. Grover, oblivious of Betty Lou’s actions, sees that the computer is on and concludes that he has found a valuable computer-repair technique.* Images

Of course, in situations where you’re just fixing a particular device (rather than an engineering design), rebreaking may be unnecessary and inconvenient. There was no need to put the dirty fuel filter back in my car. And putting a heart transplant patient’s old heart back in is not only unnecessary and inconvenient, but also dangerous. And silly.

It Never Just Goes Away by Itself

If you didn’t fix it, it ain’t fixed. Everyone wants to believe that the bug just went away. “We can’t seem to make it fail anymore.” “It happened that couple of times, but gee, then something happened and it stopped failing.” And of course the logical conclusion is, “Maybe it won’t happen again.” Guess what? It will.

Assuming that you made it fail earlier, it stopped failing (or just fails less often) because you changed the conditions somehow. If you’ve been guessing and changing things with a shotgun (tsk, tsk!), you may have even fixed it, but you certainly don’t know how, and you probably don’t want to bet your next month’s pay on its being fixed. You certainly don’t want to bet your company’s next product on it.

Go back to Chapter 4 and reread how to make intermittent failures happen more regularly. Go back to the original systems and the test scenarios that caused the bug. If you can make it happen with old software but you can’t with the latest stuff, you may have fixed it—look at the differences and figure out why.

Sometimes you run out of time. When you have to say, “Boy, that one is too hard to reproduce now; we can’t try to fix it,” you’re not going to sleep as well at night, and sure as shootin’, some customer is going to run into the problem and prove that your sleepless nights were justified. So, take advantage of that. Put some instrumentation into the system to capture information if it ever does fail in the field. Then, if it never happens, it never happens, and if it does, you’ve “Made It Fail” and you have something to look at.

A side benefit is that even if you can’t fix it with that information, at least your customers know that you’re serious about tracking it down. When they report the problem, it’s better to say, “Thanks! We’ve been trying for months to capture that incredibly rare occurrence; please e-mail us the log file,” than to say, “Wow, incredible. That’s never happened here.”

Fix the Cause

If a hardware device fails, don’t assume that it broke for no reason. If there’s a condition that will cause any good part to fail, changing the part will only buy you a little time (if any) before the new part fails too. You have to find the real failure. In the story of the shorted speaker wires at the Christmas party, it was a failure in the wires that caused the fuse in the right channel to blow. Fixing the fuse by replacing it (with the one from the left channel) just blew another fuse. Unfortunately, it was the only other fuse they had.

War Story. One of my most disappointing debugging attempts happened when I was still in college. A friend of my family gave me an integrated stereo system, complete with amplifier, AM/FM receiver, and eight-track tape deck. (Yes, it was a long time ago.) But there was a catch: It didn’t work anymore; nothing happened when you turned on the power.

I took it to school, got out a meter, and checked the power system. There was no voltage on any of the four or five wires coming out of the transformer, though the power coming in from the switch was good. Bad transformer, I concluded. Of course, not having any documentation, and not having a working transformer, I couldn’t tell what voltages were supposed to be coming out, so I couldn’t just put in any old replacement. I wrote down the part number of the transformer and ordered a new one from the manufacturer.

Many months later, the transformer arrived. I opened up the stereo and, delighted to find that the wire colors all matched, replaced the old transformer. I turned the stereo on, set it to WBCN (the Boston rock station at the time), and enjoyed the music. I did not measure the voltages on the wires.

An hour or so later, a few of us decided to go visit the WBCN studio (which was in the top of the Prudential building, a few blocks from the frat house) and make a request by holding up a funny sign outside the studio observation window. When we returned, the two guys who stayed behind told us the DJs had commented on the request, and might have played the song. But they didn’t know because soon thereafter the stereo started belching smoke and burned out.

Afterward, I removed the burned-out transformer, kicking myself for not measuring the voltages so I could replace it the next time with something easier to get. This time, I did measure the circuits that were hooked up to the wires, and I found that the eight-track deck was shorted. The new transformer didn’t have a chance, but it ran long enough to make me think I had fixed the problem.

I never did order another transformer. I threw the stereo out. Images

Obviously, I violated a lot of rules there. I didn’t understand the system, and I didn’t do enough looking. I thought I was making it fail when I turned on the power switch and nothing happened. I actually made it fail when I tried to drive the short circuit with the new transformer, but I wasn’t measuring anything at the time. And that’s because, most important, I didn’t consider that some other condition might have caused the transformer to fail.

Fix the Process

Okay, I said I wouldn’t get into quality processes, but sometimes the line between fixing a system and fixing the process that created the broken system is hard to spot. And crossing that line may be a good idea. Here’s an example: There’s oil on the floor of the factory. You could fix it by wiping it up, but the cause of the problem isn’t fixed—there’s a leaky fitting, and it’ll leak some more. So you tighten it. Is it fixed? Nope, it’ll come loose again because the machine vibrates too much, and that’s because it’s held down by only two bolts, instead of four. Whew. Finally, the real oil-on-the-floor bug has been found. You’ve followed the advice of the previous section and gone after the underlying conditions that created the failure.

Well, no. Because the next machine they install is going to have only two bolts, and . . . and . . . and . . . there’s gonna be oil on the floor again. You have to fix the design process to make sure that vibration is properly accounted for in the requirements, design, and test phases.

While we’re on the subject of design quality, I’ve often thought of ISO-9000 as a method for keeping an audit trail of the design process. In this case, the bugs you’re trying to find are in the process (neglecting vibration) rather than in the product (leaky fitting), but the audit trail works the same way. As advertised in the introduction, the methods presented in this book are truly general purpose.

Remember

If You Didn’t Fix It, It Ain’t Fixed

And now that you have all these techniques, there’s no excuse for leaving it unfixed.

Images Check that it’s really fixed. Don’t assume that it was the wires and send that dirty fuel filter back onto the road.

Images Check that it’s really your fix that fixed it. “Wubba!” might not be the thing that did the trick.

Images Know that it never just goes away by itself. Make it come back by using the original Make It Fail methods. If you have to ship it, ship it with a trap to catch it when it happens in the field.

Images Fix the cause. Tear out the useless eight-track deck before you burn out another transformer.

Images Fix the process. Don’t settle for just cleaning up the oil. Fix the way you design machines.

*Included by permission of Sesame Workshop.
