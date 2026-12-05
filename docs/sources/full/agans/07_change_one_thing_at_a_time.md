# Debugging: The 9 Indispensable Rules — Chapter 7: Change One Thing at a Time

David J. Agans

> Source: complete chapter 7, verbatim from a user-supplied EPUB, extracted with `w3m -dump` by `convert_agans.py`. Images are omitted and appear as the word `Images`; figure captions and the book's own wording are kept.

> Bibliographic record: *Debugging: The 9 Indispensable Rules for Finding Even the Most Elusive Software and Hardware Problems*, David J. Agans, AMACOM, 2002, ISBN 978-0-8144-2678-4 (ebook). EPUB SHA-256: `ce3b6c92a7f263d0027b3b2d42c3061d06e8083d8a73de3a1f5eb523756699e4`.

---

chapter

7

Change One Thing at a Time

“They say that genius is an infinite capacity for taking pains. It’s a very bad definition, but it does apply to detective work.”

—SHERLOCK HOLMES, A STUDY IN SCARLET

War Story. One weekend, we asked a debugging whiz to work with one of our software engineers. The engineer had been struggling to debug a system that moved audio data around a computer, through audio-processing hardware and software “pipes,” including another company’s software, and finally sent it out through a speaker. The sound came out bad, of course; otherwise they’d have been out doing fun weekend things. As the data went through the system, at various points it was packaged up into chunks, with some extra “framing” bits added to define the start of each chunk and the kind of data in it. At other times these framing bits were stripped off; some parts of the system assumed that framing was there, and others assumed that it wasn’t (see Figure 7-1). At some point the engineer guessed that there might be framing missing at one place in the path and made a change that added it. The audio still sounded bad.

The whiz came in to help and immediately insisted that they put known data through the pipes and watch for the failure, using instrumentation. It took a while to come up with the right test patterns and to look in the right places, but they finally saw the data getting clobbered and traced the cause to a buffer pointer error. They fixed the bug, saw that the test pattern went through the trouble spot okay, and with quiet confidence tried it out on real audio data. It still sounded bad.

Figure 7-1. An Audio Distortion Generator.

Images

They sat, confused, and began to relook at the data stream. Maybe they had done the fix wrong? Maybe the fix wasn’t really in? They spent an hour reconfirming that the fix they had done really did fix a problem. They returned to the code to reconfirm that they were running the fix, and at that point the engineer slapped his forehead. “I changed a handler to add framing. It didn’t fix anything, but I never changed it back!” It turned out that the downstream processors thought this extra framing was more audio data, and just played it. It sounded bad. The engineer removed the previous “fix,” and the system worked perfectly. The whiz quoted the “Change One Thing at a Time” rule and passed the story along for inclusion in this book. Images

Our software engineer made a change to try to fix the problem, but when it didn’t fix the problem, he assumed that it had no effect. This was a really bad assumption—it did have an effect; it clobbered the audio. It’s just that audio clobbered twice doesn’t sound much worse than audio clobbered once. When the original clobber was finally removed, his clobber was still there, and audio clobbered once sounds bad, too. When his change didn’t fix the problem, he should have backed it out immediately.

Suppose you try to take your wife’s car to work one day, but it doesn’t start. You notice that it’s in Park, and you guess that maybe it has to be in Neutral to start, so you shift to Neutral and try again. It still doesn’t start. You sheepishly ask your wife what’s up with the car, and she tells you the key is finicky and you have to turn it really far. You twist it hard, almost enough to break it off, and the car still doesn’t start. It would have started if you had shifted back to Park before trying that manly key twist technique.

Use a Rifle, Not a Shotgun

Change one thing at a time. You’ve heard of the shotgun approach? Forget it. Get yourself a good rifle. You’ll be a lot better at fixing bugs. I’ve known technicians trying to fix a bad board who just started swapping components; they might change three or four things and discover, hey, it works now. That’s kind of cool, except that they have absolutely no idea which part was the bad one. Worse, all that hacking can break other things that were fine to begin with.

Besides, if you really saw exactly what was failing, you’d need to fix only that one thing. In other words, if you think you need a shotgun to hit the target, the problem is that you can’t see the target clearly. What you really need is better light and new glasses.

Social scientists and medical researchers often use siblings, and sometimes twins, to isolate the factors they’re studying. They might look at identical twins who have been separated, since these twins are genetically identical and any differences come from environmental factors. Similarly, they might look at adopted children, using the family environment as a constant and assuming that any differences come from genetics. When your dentist is trying to find that cold-sensitive tooth, he aims a rifle-like stream of cold air at one tooth at a time; he doesn’t fill your mouth with ice chips. And in the days of series-wired Christmas tree bulbs, where the whole string went out if one bulb died, you changed one bulb at a time until the string lit up again—if you changed them all, you’d have an expensive handful of used bulbs with one unidentified bad one in it.

This is just scientific method; in order to see the effect of one variable, the scientist tries to control all of the other variables that might affect the outcome. In the popular grade school plant growth experiment, you use identical soil, an identical watering schedule, and identical seeds, but you vary the amount of light that the plants get. Thus, any variation in plant size is due to sunlight time. If you give them all the same amount of sun, but you vary the amount of water, any variation is due to the amount of water. If small plant size is the bug you want to fix, and you change the pot color and the watering schedule and the sunlight exposure, you won’t figure out that pot color has nothing to do with your problem.

If you’re working on a mortgage calculation program that seems to be messing up on occasional loans, pin down the loan amount and the term, and vary the interest rate to see that the program does the right thing. If that works, pin down the term and interest rate, and vary the loan amount. If that works, vary just the term. You’ll either find the problem in your calculation or discover something really surprising like a math error in your Pentium processor. (“But that can’t happen!”) This kind of surprise happens with the more complex bugs; that’s what makes them complex. Isolating and controlling variables is kind of like putting known data into the system: It helps you see the surprises.

War Story. I was writing software for a third-party device to capture video from a laptop’s VGA output so it could be transmitted and displayed on another computer. Since laptop VGA signals have varied resolution and timing, and have no clock signal to tell you what’s going on, you have to sample the video picture coming at you and, by looking at where the edges of the video (surrounded by black) show up, figure out how many pixels the image is, how fast the clock is, and where exactly the edge of each pixel is compared to the capture board’s clock.

This was difficult, since each measurement involved setting up a timing guess, measuring the results against it, and then using those results to recalculate the timing for guessing the next parameter. When I first ran the system, it failed miserably, of course. (We always give it a shot, though, don’t we?) The interaction between each measurement and the timing for the next measurement made it difficult to analyze the results, but the problem seemed to be determining where the pixel edges were with respect to my clock.

I ran my procedure again, but with all measurements bypassed and set to default values, except for the pixel sample point delay (phase) parameter. This I manually moved through each of eight positions (see Figure 7-2). When the sample point crossed from one input pixel to the next, the system would be sampling the video one clock earlier. I expected the output video to jump one pixel to the left; instead, it jumped right at one phase, then jumped back to the left again at a later phase. This made no sense, but since there were no other variables changing, I knew it was really happening.

Figure 7-2. Finding the Pixel’s Edge.

Images

I presented the data to the third-party vendor; the vendor looked into the problem and discovered that the phase parameter I was using had been misdocumented. As I increased the parameter from 0 to 359, instead of the actual sample phase going from 0 to 359 degrees as documented, it went from 0 to 89 degrees, then jumped back to –270 degrees, and then went forward to –1 degree. The video jumped right when the phase jumped backward, then jumped left when it later recrossed the pixel boundary on its way to the starting position again. Images

I would never have believed that the phase parameter was faulty if I hadn’t pinned down everything but the phase, and then varied it through known values. Since the phase was the only thing that was changing, it had to be the cause of the jump.

Grab the Brass Bar with Both Hands

In many cases, you’ll want to change different parts of the system to see if they affect the problem. This usually should be a warning that you’re guessing rather than using your instrumentation well enough to see what’s going on. You’re changing conditions instead of looking for the failure as it occurs naturally. This can hide the first problem and cause more. It’s exactly what our software engineer did wrong with the audio framing.

On nuclear-powered subs, there’s a brass bar in front of the control panel for the power plant. When status alarms begin to go off, the engineers are trained to grab the brass bar with both hands and hold on until they’ve looked at all the dials and indicators, and understand exactly what’s going on in the system. What this does is help them overcome the temptation to start “fixing” things, throwing switches and opening valves. These quick fixes confuse the automatic recovery systems, bury the original fault beneath an onslaught of new conditions, and may cause a real, major disaster. It’s more effective to remember to do something (“Grab the bar!”) than to remember not to do something (“Don’t touch that dial!”). So, grab the bar!

War Story. At a Christmas party at our fraternity house one year, a brother (appropriately nicknamed “The Bungler”) set up his stereo system in the living room to provide festive holiday music. He ran the wire to the right speaker along the wall, and when he got to the fireplace (which no one ever used, even though it had logs freshly arranged and ready for a fire), he ran the wires behind the logs. Sure enough, at some point in the evening, someone lit the fire, and soon thereafter, to the warm glow of a Yule blaze, the right speaker shut off. The insulation on the wires had melted and shorted out the right channel of the amplifier, blowing the right channel fuse. The brothers didn’t think of this, however, and with dates hanging on their arms and eggnog dancing in their heads, they were not about to break out meters or look at fuses. They decided to see whether the problem was the speaker or the amplifier, so they swapped the wires at the amplifier between the right and left
speakers. When they turned on the amplifier, of course, the left channel was shorted out and the left fuse blew. Now neither speaker worked, and the party was without music. Bah! Humbug! They’d have been better off if they’d stayed at the eggnog bar (and held on with both hands). Images

Change One Test at a Time

Sometimes, changing the test sequence or some operating parameter makes a problem occur more regularly; this helps you see the failure and may be a great clue to what’s going on. But you should still change only one thing at a time so that you can tell exactly which parameter had the effect. And if a change doesn’t seem to have an effect, back it out right away!

Compare with a Good One

Once you have a way to make a system fail or not (even if it’s just random), you have a wonderful opportunity to be a differencing engine. (Be a differencing engine! See the world! Or, at least, see the differences!) Using two cases, one that failed and one that didn’t, compare scope traces, code traces, debug output, status windows, or whatever else you can instrument. I’ve found many bugs simply by looking at two debug logs side by side, one of a case where the system worked and one where it didn’t, and noting the difference between them. “Wow! Look at that! The videophone call that worked set the phone number field to 1-700-VID-TEST as expected, but the one that failed somehow set it to 1-700-BAD-JEST.”

If you’ve made a whole bunch of code changes between the two tests or set up a different scenario for the two tests, then the tests will be hard to compare; you’ll constantly have to account for differences that aren’t due to the bug. You want to narrow down the differences between those two traces to only the bug. Get all that other stuff out of there. Try to get both logs from the same machine on consecutive tries—don’t use different machines, different software, different parameters, different user input, different days, or different environments. Don’t even wear a different shirt; it just might hide the bug. (Don’t laugh; there’s a war story in the next chapter in which the pattern of my shirt was a key factor.)

That’s not to say you shouldn’t instrument things that aren’t related to the bug. You don’t really know what’s related to the bug yet, so you want all the instrumentation you can get. And if it’s not related to the bug, it’ll come out the same on both logs. Yes, you’ll have to paw through a whole bunch of irrelevant data, but the same irrelevant data will be in both logs, and you can skim right over it. In Chapter 4, “Make It Fail,” I talked about seeing the failure in the difference between captured logs of a good video call and a bad one; we didn’t know what we were looking for, so we had to filter through a lot of similar stuff to see the surprise command in the bad call.

Okay, this isn’t as easy as it sounds. I’ve often been asked to explain how I do it—look at a couple of logs and spot what the problem is. I’ve been asked to teach a course for entry-level testers on how to do it. I’ve been asked to write a software filter that will read a log automatically and find the bad stuff. But finding the bad stuff isn’t something you can teach a beginner or write a program to do. What you’re looking for is never the same as last time. And it takes a fair amount of knowledge and intelligence to sift through the irrelevant differences, differences that were caused by timing or other factors. This knowledge is beyond what a beginner has, and this intelligence is beyond what software can do. (A.I. waved good-bye, remember?) The most that software can do is help you to format and filter logs so that when you apply your superior human brain (you do have a superior one, don’t you?) to analyzing the logs, the differences (and possibly the cause of the differences)
will jump right out at that brain.

When you look at a long, complex log, you’ll be tempted to look at suspect areas only, and that’s fine if you find something right away. But if you don’t, be prepared to look at the whole log—you don’t know where the difference will show up.

And I have to warn you: This is probably the most mind-numbingly boring task you will ever have to do. Grab a strong cup of coffee, prop your eyelids open with toothpicks, and slog your way through it. (On second thought, forget the toothpicks. You could put an eye out with those things!)

What Did You Change Since the Last Time It Worked?

War Story. In my college years I worked in a furniture shop, and one day a coworker said, “Hey, you’re from MIT. You probably know all about stereos; maybe you can fix my problem.” Well, I didn’t really know all about stereos, but I used them, and I thought I might be able to help. She told me she had just taken her turntable in for repair and now it sounded terrible. (For you youngsters, a turntable is a record player. It plays those big black vinyl discs that come in cardboard sleeves and actually have music on both sides.) She noted that the repair shop had replaced the cartridge (which generates the electrical signal from the needle that rides on the record). We went over to her place to check it out; she played a record, and it indeed sounded terrible. In fact, it reminded me of the time I plugged a portable tape deck into an amplifier and turned the tape deck volume up too loud for the amplifier input to handle—it sounded very harsh and distorted. “Input volume too loud” was the
first thing that came to my mind.

I knew (because she told me) that a change had been made since the last time it sounded good: The cartridge had been replaced. I also knew from setting up stereos that there were two kinds of cartridges, magnetic and ceramic, and that they usually had two different types of inputs on the back of the amplifier (see Figure 7-3). This was because one of them was louder than the other. The problem seemed pretty clear to me: She had switched from a low-volume cartridge to a high-volume one, but she plugged it into the same place she had plugged it into before, and now it was overdriving the input.

I didn’t know which kind of cartridge was which, but I figured that switching the cable would do the job. I looked around the back of the stereo and found, to my delight, that it was even easier than that: There was a switch. I flipped it, and immediately the music sounded great. In fact, since she had just gotten a brand new needle and cartridge, it sounded better than it had ever sounded before. Total analysis time: about thirty seconds. Total resulting apparent godlike technical prowess: huge. (Total resulting amorous liaisons: zero. Oh, well, godlike technical prowess just wasn’t hot in those pre-dot.com days.) Images

Figure 7-3. How We Played Music in the Old Days.

Images

Sometimes the difference between a working system and a broken one is that a design change was made. When this happens, a good system starts failing. It’s very helpful to figure out which version first caused the system to fail, even if this involves going back and testing successively older versions until the failure goes away. Once it does, go forward to the next version and verify that the failure occurs again. Once you’ve taken that step, you’ve at least narrowed down the problem to something that changed between those two versions. Of course, you have a complete source design tracking system, so you can very quickly look at all the differences between any two versions. (You do, don’t you? If you don’t, get one. Now. See the next rule, “Keep an Audit Trail,” for more on this.) Assuming that the change was not a complete overhaul of the system, this gives you a very sharp focus on the problem.

Usually, the new design is faulty; that’s why we test new designs before shipping them. Sometimes the new design of one section is incompatible with another, perfectly good section. That was the case with the stereo system in the story—the new cartridge was fine, but the amplifier needed to be changed to accommodate it.

Some cases are tricky, though. Sometimes the problem has existed for a long time, but it doesn’t show up until something else changes, like the timing or the database size. You may think you’ve broken it with version 5.0, but in fact what you’ve done is expose it; it’s been broken since version 3.1. Often a new piece of code or a new hardware revision sets up new conditions that make an old, used-to-be-reliable subsystem fail. The subsystem had a hole in it, but you never wandered to where you could fall through it before. You may be tempted to go after the “bug” that leads you to that hole, and this can sometimes be the right short-term fix, but what you really want to do is plug the hole.

War Story. After living in an old house for several years, we found water dripping from the first-floor ceiling around the stairs during a late winter rainstorm. I worked my way up trying to find the source of the water, and found myself in the crawl space around the attic, where water was dripping in through the icedammed roof. It was running in along one of the rafters, then hitting a credit-card-sized tab of metal that had been driven into the rafter. This deflected the water downward, so that it dripped onto the floor and down through the house. Nearby was an old plastic tub, like you’d put into a sink and soak dishes in. When we moved in, the tub had been directly under the tab, but I had been crawling around in the space over the summer doing wiring and had kicked it out of position, unaware of its purpose.

I had introduced a “bug” while working on the wiring: I moved the tub out of position. Of course, I used the obvious short-term fix for the “bug”—I moved the tub back under the leak. But that was only temporary. The next summer we fixed the real bug that the tub repositioning had only exposed: We had the roof reshingled. Images

Remember

Change One Thing at a Time

You need some predictability in your life. Remove the changes that didn’t do what you expected. They probably did something you didn’t expect.

Images Isolate the key factor. Don’t change the watering schedule if you’re looking for the effect of the sunlight.

Images Grab the brass bar with both hands. If you try to fix the nuke without knowing what’s wrong first, you may have an underwater Chernobyl on your hands.

Images Change one test at a time. I knew my VGA capture phase was broken because nothing else was changing.

Images Compare it with a good one. If the bad ones all have something that the good ones don’t, you’re onto the problem.

Images Determine what you changed since the last time it worked. My friend had changed the cartridge on the turntable, so that was a good place to start.
