# Debugging: The 9 Indispensable Rules — Chapter 5: Quit Thinking and Look

David J. Agans

> Source: complete chapter 5, verbatim from a user-supplied EPUB, extracted with `w3m -dump` by `convert_agans.py`. Images are omitted and appear as the word `Images`; figure captions and the book's own wording are kept.

> Bibliographic record: *Debugging: The 9 Indispensable Rules for Finding Even the Most Elusive Software and Hardware Problems*, David J. Agans, AMACOM, 2002, ISBN 978-0-8144-2678-4 (ebook). EPUB SHA-256: `ce3b6c92a7f263d0027b3b2d42c3061d06e8083d8a73de3a1f5eb523756699e4`.

---

chapter

5

Quit Thinking and Look

“It is a capital mistake to theorize before one has data. Insensibly one begins to twist facts to suit theories, instead of theories to suit facts.”

—SHERLOCK HOLMES, A SCANDAL IN BOHEMIA

War Story. Our company built a circuit board that plugged into a personal computer and included its own slave microprocessor, with its own memory (see Figure 5-1). Before the host (main) computer could start up the slave microprocessor, it had to download the slave’s program memory; this was accomplished with a special mechanism in the slave, which allowed data to be sent from the host through the slave to the memory. When this was done, the slave would check for errors in the contents of the memory (using a magical thing called a checksum). If the memory was okay, the slave would start running. If it wasn’t okay, the slave would complain to the host and, given that its program was corrupt, would not try to run. (Obviously, this microprocessor would not go far in politics.)

Figure 5-1. The Corrupt System.

Images

The problem was that occasionally the slave would report an error and stop after the download. It was intermittent, happening maybe one in ten times and only in some of the systems. And, of course, it needed only one bad byte out of the 65,000 downloaded to cause the error. A couple of junior hardware guys were assigned to find and fix the problem.

They first wrote a test program in which the host wrote data across the host bus into one of the slave micro’s registers, and then read it back again. They ran this “loopback” test millions of times, and the data they wrote always came back correct. So they said, “Well, we’ve tested it from the personal computer host bus down and into the slave micro, and that works fine, so the problem must be between the slave micro and the memory.” They looked at the memory interface (trying to understand the circuit, which is a good thing, of course) and found that the timing was barely acceptable. “Gee,” they said, “maybe there isn’t quite enough hold time on the address for the memory even though it was supposed to be a glueless interface.” (Junior engineers really do talk like that—except they use stronger words than gee.)

They decided to fix the timing and proceeded to design a small circuit board that would plug into the socket of the microprocessor. The board would contain the original micro along with some circuitry between the micro and the memory (see Figure 5-2). This design-and-build project took a long time; they were using a hand-wired prototype board, it was a complex chip, and there were wiring errors. They eventually managed to get the thing plugged in and working so they could finally, after several months, see whether this would solve the problem. It didn’t. The memory still occasionally failed the checksum test.

Figure 5-2. The Junior Engineers’ Solution.

Images

Our senior engineer had been fairly uneasy about this whole approach to begin with, since no one had yet seen what was actually going wrong. Now he insisted that we see the bad data going into the memory. He got onto the job, broke out the heavy-duty logic analyzer, painstakingly hooked it up, and tried to figure out why the data was bad. He didn’t really see any bad signals going in, but it was tough to figure out whether the data was right, because it was program data and looked random anyway. So he wrote a test that put a known, regular pattern of data in, a repeating loop of “00 55 AA FF.” He expected to see errors in the data, like “00 54 AA FF,” but what he actually saw was “00 55 55 AA FF.” It wasn’t that the wrong data was being written in, but that the right data was being written in twice.

He went back to the host bus side, put a scope on a few signals, and found that there was noise on the write line; because of other circuitry on the board, it had a small glitch in the middle that was occasionally big enough to make the pulse look like two pulses (see Figure 5-3).

When you write a register and read it back, as in the junior engineers’ original test, using two write pulses just writes it twice; it still reads back correctly. But when you’re downloading data through the chip, where each write sends another byte of data to the next location in memory, using two write pulses means that the second write goes to the next location and everything after that is off by one address. And you get a checksum error. We lost several months chasing the wrong thing because we guessed at the failure instead of looking at it. Images

Figure 5-3. What the Senior Engineer Saw.

Images

Actually seeing the low-level failure is crucial. If you guess at how something is failing, you often fix something that isn’t the bug. Not only does the fix not work, but it takes time and money and may even break something else. Don’t do it.

“Quit thinking and look.” I make this statement to engineers more often than any other piece of debugging advice. We sometimes tease engineers who come up with an idea that seems pretty good on the surface, but on further examination isn’t very good at all, by saying, “Well, he’s a thinker.” All engineers are thinkers. Engineers like to think. It’s a fun thing to do, and it sure beats physical labor; that’s why we became engineers in the first place. And while we think up all sorts of nifty things, there are more ways for something to be broken than even the most imaginative engineer can imagine. So why do we imagine we can find the problem by thinking about it? Because we’re engineers, and thinking is easier than looking.

Looking is hard. Like the senior engineer in the example, you have to hook up a scope and a logic analyzer, which is very difficult, especially with chips so dense that you can’t just clip on a probe. You’ve got to solder wires onto tiny pins, program logic analyzers, and figure out complex triggers. (In fact, I wondered whether this example was too long to open this chapter with, but I used it anyway because it helps make the point. Looking is often, if not always, more complicated than we would like.) In the software world, looking means putting in breakpoints, adding debug statements, monitoring program values, and examining memory. In the medical world, you run blood tests and take x-rays. It’s a lot of work.

The shortcut, especially given Rule 1, “Understand the System,” is to just try to figure it out:

“Well, it must be the rammafram because it only fails when I turn on the frobnivator.”

“I ran a simulation and that worked fine, so the problem can’t be there.”

And in the memory problem, “The timing is marginal. We’d better redesign the whole circuit. That will fix it.”

Those are all very easy (and popular!) statements to make (well, maybe not the frobnivator statement), and seem to offer easier ways to find the problem, except that they usually don’t.

I once worked with a guy who was pretty sharp and took great pride in both his ability to think logically and his understanding of our products. When he heard about a bug, he would regularly say, “I bet it’s a such-and-such problem.” I always told him I would take the bet. We never put money on it, and it’s too bad—I would have won almost every time. He was smart and he understood the system, but he didn’t look at the failure and therefore didn’t have nearly enough information to figure it out.

When you’re all done disproving your bad guesses, you still have to find the bug. You still have the same amount of work to do that you had before, only now you have less time. This is bad, unless you’re one of those people who believe that the sooner you fall behind, the more time you have to catch up. So here are some guidelines to help you look before you think.

See the Failure

It seems obvious that if you want to find a failure, you have to actually see the failure occur. In fact, if you don’t see the failure, you won’t even know it happened, right? Not true. What we see when we note the bug is the result of the failure: I turned on the switch and the light didn’t come on. But what was the actual failure? Was it that the electricity couldn’t get through the broken switch, or that it couldn’t get through the broken bulb filament? (Or did I flip the wrong switch?) You have to look closely to see the failure in enough detail to debug it. In the slave micro story, the junior engineers didn’t look at the memory being written incorrectly as a result of bad timing. And had they looked, they wouldn’t have seen it, because it wasn’t happening.

Many problems are easily misinterpreted if you can’t see all the way to what’s actually happening. You end up fixing something that you’ve guessed is the problem, but in fact it was something completely different that failed. Because you didn’t actually see a bit change, a subroutine get called with the wrong parameter, or a queue overrun, you go and fix something that didn’t actually break. Not only haven’t you fixed the problem, but you might actually change the timing so it hides the problem and makes you think you fixed it. Even worse, you may break something else. At best, it costs you money and time, like the guy who buys a new set of golf clubs instead of having a golf pro analyze his swing. New clubs aren’t going to help his slice, the golf lesson is cheaper, and he’ll hit a lot of double-bogey rounds until he finally relents and takes the lesson.

War Story. My boss did a favor for a neighbor who happened to sell pumps for a living. The neighbor felt that he owed a return favor and promised, “If you ever need a new well pump, I’ll take care of it, and I’ll set you up with the best pump there is.” One week, while my boss was away on business, his wife heard a motor run for ten seconds or so, then stop. It happened only occasionally, every few hours. Since her husband was away, she called the neighbor to see what he thought. “It’s the well pump!” he responded, and he proceeded to take care of the problem the next day. His crew came over, pulled the old pump, installed the new one, and left, having done a good job and having returned a favor. Except that messing with the pump stirred up the sediment in the well so that they had to deal with murky water and chlorine for a few days. Oh, and also the motor sound kept on happening.

That evening, when my boss spoke to his wife on the phone, he found out about this turn of events. “What made you think it was the pump? Was there any loss of water pressure?” “No.” “Any puddles on the basement floor?” “No.” “Did anyone actually stand near the pump when it made the noise?” “No.”

It turned out that before he left, my boss had decided to put some air into his tires and had used an electric compressor in the garage. When he left, he left the compressor on, and as air leaked out of the hose, every now and then the motor would kick in to bring the pressure back up. The old water pump was fine; while replacing it didn’t actually cost my boss any money, he did have to deal with the subsequent sediment and chlorine. And I imagine his wife and his neighbor had to deal with the subsequent comments about their debugging techniques. Images

War Story. An associate of mine told me about a problem his company had with a server computer that apparently crashed and restarted late every evening, at about the same time. They had logs of the restart, but nothing that indicated what had caused the problem. They tried to monitor processes that were running automatically, figuring that since the server failed at about the same time every evening, the problem must be something automatic. But after a few weeks of this, nothing seemed to correlate. So my friend decided to stay at work late and just watch the machine. At a little after 11 P.M., the machine’s power suddenly went off. My friend looked behind him and found the janitor, who had just unplugged the server to “borrow” the outlet for his vacuum cleaner. The janitor figured it was okay, since he’d been doing it every night for weeks. The problem was obvious once someone actually looked at it while it failed. Images

Make sure you see what’s actually going wrong. Looking is usually much quicker than the guesswork shortcut, because the shortcut often leads nowhere.

See the Details

The examples just given are extreme—the amount of looking required was minimal (although the protagonists didn’t even do that at first). More typically, each time you look into the system to see the failure, you learn more about what’s failing. This will help you decide where to look even deeper to get more detail. Eventually, you get enough detail that it makes sense to look at the design and figure out what the cause of the problem is.

War Story. We were working on video compression software, which transmits video from one place to another using very few bits. If it’s working right, you get pretty good video out; if it’s not, the picture looks blocky and strange. Ours was looking more blocky and strange than we intended, so we figured something was wrong somewhere.

Now, video compression uses many techniques to save bits; rather than just sending all the pixels (dots) in each frame (at thirty frames per second), it tries to eliminate redundant information. For example, if the background hasn’t changed, it sends a “no change” bit and the other side just redisplays the background from the previous frame. There are dozens of different, interrelated mechanisms like this, all affecting the video quality and all very difficult to analyze and correct. Without a better idea of what was really happening, we could have guessed and coded for months in our efforts to improve the video.

One compression technique, called motion estimation, searches to see if a part of a picture (like my hand) has moved to a new place in the next frame (like when I wave). (Video compression engineers do a lot of hand waving.) If it can find motion, it can represent the new picture in a few bits, essentially saying, “This part of the picture is just the previous picture moved X pixels over and Y pixels up” (see Figure 5-4). It doesn’t have to say what the part looks like; as in the background case, the other side already knows that from the previous picture. If it can’t find motion, it has to describe the hand all over again, which takes lots of bits and produces a low-quality picture.

Figure 5-4. Motion Estimation.

Images

The moving objects looked the worst, so we decided to take a deeper look at the motion estimation. But we didn’t try to optimize yet, or even to analyze the code. We just wanted to see if the system was finding the moving objects. So we added some software that would show detected motion as little squares right on the output screen, coded by color for direction and by brightness for magnitude. Now when I moved my hand downward, I saw it covered with orange boxes, and the faster I moved it, the brighter the boxes were. When I moved my hand upward, I saw purple. When I waved it left or right, I saw green and blue boxes, but there weren’t nearly as many.

Wondering why the system wasn’t detecting left-right motion as well, we output detailed snapshots of the motion calculations onto a separate debug monitor, including information about how well the picture matched at any search location. We were surprised to see that the software was searching only a few horizontal locations and skipping the rest. The match algorithm wasn’t broken; the reason it was missing matches was that the search algorithm wasn’t looking in all the possible places. We fixed the simple bug in the search code and got lots of horizontal motion detection, as well as a much better picture. Images

How deep should you go before you stop looking and start thinking again? The simple answer is, “Keep looking until the failure you can see has a limited number of possible causes to examine.” In the previous example, once we saw that the search was incomplete, we looked at the search code and found the bug. The visible failure was that the search never got to all the locations. Should we have then stepped through the code to watch it fail? Probably not—the search was controlled by one small, simple software routine. Should we have looked at the code earlier, after we saw that we weren’t detecting horizontal motion? Absolutely not—there are lots of ways the search could fail, even if it looked at every position. We would have wasted time examining the code that decides whether the picture matches, instead of concentrating on where it searches. So we didn’t stop there; we went deep enough to see that the problem was a search failure and not a match failure.

In the well pump example, they started fixing the problem without even going into the basement to listen. If they had, they’d have heard that the sound was coming from the compressor in the garage, rather than from the pump in the well. They made their guess while there were still too many machines that could possibly be at fault.

Experience helps here, as does understanding your system. As you make and chase bad guesses, you’ll get a feel for how deep you have to see in a given case. You’ll know when the failure you see implicates a small enough piece of the design. And you’ll understand that the measure of a good debugger is not how soon you come up with a guess or how good your guesses are, but how few bad guesses you actually act on.

Now You See It, Now You Don’t

Seeing the failure in low-level detail has another advantage in dealing with intermittent bugs, which we’ve discussed before and will discuss again: Once you have this view of the failure, when you think you’ve fixed the bug, it’s easy to prove that you did fix the bug. You don’t have to rely on statistics; you can see that the error doesn’t happen anymore. When our senior engineer fixed the noise problem on our slave microprocessor, he could see that the glitch in the write pulse was gone.

Instrument the System

Now that you’ve decided to open your eyes, the next thing you need to do is shed some light on the subject. You have to put instrumentation into or onto the system. Into the system is best; during design, build in tools that will help you see what’s going on inside. What the heck, you’re building in the bugs at that point; you might as well build in the debugging tools as well. But since you can’t predict at design time everything you’ll need to see at debug time, you’ll miss things, and you’ll have to either build special versions of the system just to include the instrumentation or add on external instrumentation.

Design Instrumentation In

In the world of electronic hardware, this means test points, test points, and more test points. Add a test connector to allow easy access to buses and important signals. These days, with programmable gate arrays and application-specific integrated circuits, the problem is often buried inside a chunk of logic that you can’t get into with external instruments, so the more signals you can bring out of the chip, the better off you’ll be. Make all registers readable as well as writable. Add LEDs and status displays to help you see what’s going on in the circuit. Have you noticed that some personal computers can tell you the temperature of the main processor when you run the system status software? That’s because the designers built the temperature sensor in—since the processor is usually all closed up inside the case, that’s the only way to tell when it gets too hot.

In the software world, the first level of built-in instrumentation is usually compiling in debug mode so you can watch your program run with a source code debugger. Unfortunately, when it’s time to ship that program, you have to compile in release mode, so the source debugger is not an option for debugging product code. So you turn to your next option (no, not quitting the business and becoming a rock star), which is to put interesting variables into performance monitors so you can watch them during run time. In any case, implement a debug window and have your code spit out status messages. Of course, make the window capable of saving the messages into a debug log file.

The more status messages you get, the better, but you should have some way to switch selected messages or types of messages on and off, so you can focus on the ones you need in order to debug a particular problem. Also, spewing messages to a debug window often changes timing, which can affect the bug. (A common lament is that turning on the debugger slows the system enough to make it stop failing—“That’s why they call it a debugger.” See “The Heisenberg Uncertainty Principle” a little further on.) Sending too many messages to a window may also bring the system processor to its knees; when every mouse click takes thirty-five seconds, you tend to get annoyed.

Status messages can be switched on and off at three different levels: compile time, start-up time, and run time. Switching at compile time saves code, but it prevents debugging after you’ve released the product. Switching at start-up time is easy to implement, but it means that you can’t debug a problem once the system is running. Switching at run time is harder to code but allows the ultimate flexibility—you can debug at any time. If you use start-up or run-time switches, you can even tell a customer how to turn status messages on and debug remotely. (This is a good reason to make sure your debug statements are spelled right and contain no obscene, politically incorrect, or cynical antimanagement content.)

The format of your status messages can make a big difference in later analysis. Break the messages into fields, so that certain information always appears in a particular column. One column should be a system time stamp that’s accurate enough to deal with timing problems. There are many other candidates for standard columns: the module or source file that outputs the message; a general code for message type, such as “info,” “error,” or “really nasty error”; the initials of the engineer who wrote the output message, to help track down who worked on what and why they can’t spell; and run-time data such as commands, status codes, and expected versus actual values to give you the real details you’ll need later. Finally, by using consistent formats and keywords, you can filter the debug logs afterward to help you focus on the stuff you need to see.

In embedded systems (where the computer has no display, keyboard, or mouse), software instrumentation means adding some sort of output display: a serial port or a liquid crystal display panel. Most DSPs have development ports for monitoring the real-time operating system from a separate PC. If the embedded processor is built into another computer, use the main processor’s display; add communication such as shared memory locations or message registers between the embedded processor and the main computer. For looking at code timing problems without a real-time operating system, add a couple of hardware bits that you can toggle up and down when you get into and out of routines; you can look at these bits with a hardware scope. An in-circuit emulator gives you a way to trace through all the silly and mischievous things your code does when it thinks no one is watching.

Be careful with in-circuit emulators, though—while they’re a great tool for debugging software, they’re notoriously not the same as the hardware processor you normally plug in. Not only are there timing and memory mapping differences, but sometimes entire functions are removed. As a result, emulators can’t be used to verify the hardware design of an embedded processor circuit. However, once you’ve designed a circuit that can handle the eccentricities of the emulator, it’s a marvelous way to instrument embedded circuit software.

The bottom line here is that you should think about debugging right from the start of the design process. Make sure that instrumentation is part of the product requirements. Make sure that hooks for instrumentation are part of every functional spec and API definition. Make the debug monitor and analysis filter part of your standard utility set. And there’s a bonus: Besides making the eventual debugging process easier, thinking about what needs instrumentation helps you design the system better and avoid some of the bugs in the first place.

Build Instrumentation In Later

No matter how much thinking you do during design, when you start debugging, you’re going to have to look at something you didn’t anticipate. This is okay; you just have to build in the instrumentation when you need it. But there are some caveats.

Be careful to start with the same design base that the bug was found in (so you don’t simulate the failure) and add what you need. This means the same build of software and/or the same revision of hardware. Once you get the instrumentation in, make it fail again to prove that you did use the right base, and that your instrumentation didn’t affect the problem. (See the Heisenberg section a little later.) Finally, once you’ve found the problem, take all that stuff out so it doesn’t clutter up the resulting product. (Of course, you should always keep a copy around in case you need it later—comment or “#ifdef” it out instead of deleting it.)

The nice thing about ad hoc instrumentation is that it can show you whatever you need to see:

War Story. I had a programmable gate array once that was acting strange, so I recompiled it to use a couple of spare external pins as scope probes into the system. I had to recompile the array every time I wanted to look at a new signal, but I was able to see what I needed and solve the problem. Images

Raw data from a program is often in a form that isn’t convenient to analyze. No problem; your ad hoc instrumentation can massage the data to make the details you need more obvious:

War Story. We had a communications system that was corrupting the data as it traveled through several buffer stages. We didn’t know whether data was getting overwritten or dropped, so we added debug statements that output the values of the pointers for the memory buffers. The pointers were large hex numbers, and it was really the size of the space between them that we were worried about, so we added a calculation to determine the difference between the pointers (including the wraparound at the end of the buffer) and output that, too. It was then easy to see that the read pointer was occasionally getting bumped up an extra time, which eventually caused data to be read out ahead of where it was being written. We analyzed the small part of the code that touched the pointer and quickly found the bug. Images

What should you look for? Look for things that will either confirm what you expect or show you the unexpected behavior that’s causing the bug. In the next chapter, “Divide and Conquer,” you’ll get some more detailed search strategy tips, but at this level, the key is to get pertinent details. Look at variables, pointers, buffer levels, memory allocation, event timing relationships, semaphore flags, and error flags. Look at function calls and exits, along with their parameters and return values. Look at commands, data, window messages, and network packets. Get the details. In the motion estimation story, we found the bad search algorithm by outputting the search locations and match scores.

Don’t Be Afraid to Dive In

I’ve seen advice on debugging production (i.e., released) software that says, “Since you can’t modify the software and it has no source debugging capability, you should use the existing APIs and swap modules in and out to isolate the failing module.” I hate this advice. It violates the “don’t simulate the failure” rule; presupposes that your APIs and modules are conveniently architected; and, even if you do isolate the problem to a module, leaves you with no way of looking any deeper, so that you have to think and not look. Ugh.

If there’s a bug in the code, you’re going to have to rebuild the software in order to fix it. Therefore, you should be willing to rebuild the software in order to find the bug in the first place. Make a debug version so you can see the source. Add new debug statements to look at the parameters you really need to see. “Quit Thinking and Look,” and then, when you’ve fixed the bug, “#ifdef” all that stuff out and ship production code again.

Earlier, I mentioned sending an engineer to the customer site with a taxi-load of instrumentation. Because customer sites are usually production code and it’s difficult to build software offsite, field engineers usually have to use add-on or already built-in instrumentation. But when that isn’t enough, you’ll want to create a simulation in your own lab so you can add tests to the software. Of course, you need to make sure that it actually fails in the lab in order to be sure that you got away with your simulation. If it doesn’t fail in the lab, you’ll have to add instrumentation to the software in the field; send the engineers to Aruba with a laptop and a modem; then build what they need in the lab and e-mail it to them.

Add Instrumentation On

If you didn’t or couldn’t build instrumentation in, at the very least, add it on. In hardware, use meters, scopes, logic analyzers, spectrum analyzers, thermocouples, or whatever else you need to see your hardware. You’ll need extender boards if you’re working inside a PC. Also, all your equipment has to be fast enough and accurate enough to measure the sorts of things you’re looking for. A low-frequency scope isn’t going to help you find high-frequency problems, and a digital logic analyzer isn’t going to help you see noise and glitches. Your finger may tell you that a chip is too hot to touch (and that you were foolish to touch it), but it won’t tell you if the chip is too hot to run properly.

For software, if you can’t use a debugger to get an inside view of your code, sometimes you can hook up a bus-oriented analyzer that can disassemble the instructions as they go by. Because you get only assembly language debugging, however, this is a last resort, unless you’re one of those “wooden ships and iron men” diehards who waxes nostalgic over assembly language. (The warning signs: You know the ASCII code, you can add and subtract in hexadecimal, and you really care about the state of the carry bit.)

War Story. We once used a VCR as an external instrument to debug a video display problem. It looked as if the system was displaying frames out of order, but we recorded the video and then used the frame-by-frame stepping feature of the VCR to show that the system was actually displaying the same frame twice, and that the interlace of the TV made that seem like the video actually went backward. Images

Instrumentation in Daily Life

In the medical world, we take temperatures with a thermometer and look for cancer with x-rays. Electrocardiography machines (which measure electrical signals in the heart) have a probe pod that looks exactly like a logic analyzer pod; they might have used the same plastic case. We have to use these external instruments, because it’s too late in the design cycle to build internal instrumentation into the human body. But part of modern medical science is discovering what instrumentation is already built in. Examples of this are marker genes for hereditary diseases or the presence of chemicals that indicate prostate cancer. (In that case, using the built-in instrumentation is a lot more pleasant than the alternative digital probe!)

Plumbers build instrumentation into the system when they add a temperature gauge to a boiler or a pressure gauge to a water tank. (In the well pump story, if they had checked the well pressure gauge, they would have seen that the pump was just fine. The air compressor had a gauge, too, which was undoubtedly drifting down slowly, and then up quickly when the compressor ran.)

“Only the spoon knows what is stirring in the pot.”

—SICILIAN PROVERB

To find air leaks in a house, we dangle a ribbon around the window frames and electrical outlets and look for drafts; if we can afford it, we might use an infrared sensor to look for cool spots. When you have a leak in a bicycle tire, you swab soapy water on it and look for the bubbles. (This is assuming that you can’t just look for the huge nail in the tire, a form of builtin instrumentation.) You use soap bubbles to look for leaks around the gas tank of the backyard grill; you don’t want to use the built-in instrumentation (a fiery explosion)—there’s too much at steak. (Sorry.) Natural gas has a rotten egg odor added to it for the sole purpose of making it detectable when it’s leaking. Scanning a beach with a metal detector sure beats digging randomly to find those old pennies and hair clips.

The Heisenberg Uncertainty Principle

Heisenberg was one of the pioneers of quantum physics. He was working with really light, really tiny atomic particles, and he realized that you can measure either where a particle is or where it’s going, but the more precisely you measure one of these aspects, the more you disturb the other. You just can’t get an accurate measurement, because your probes are part of the system. Which is to say, your test instrumentation affects the system under test.

The effect that a debugger has on timing was mentioned earlier. Any instrumentation can affect the system, to varying degrees. A scope probe adds capacitance to the circuit. Debug software versions affect timing and code size. Adding an extender card to a PCI bus changes the bus timing. Even opening the cover of a PC changes the temperature of the parts inside.

This is unavoidable. (I’m certain of it.) You just have to keep it in mind so the effects don’t take you by surprise. Also, some instrumentation methods are less intrusive than others. Finding minerals with sonar is nicer to the environment than digging up a few square miles of coal country. An x-ray or a CAT scan is less intrusive than exploratory surgery—but may not be enough.

As mentioned in “Make It Fail,” even minor changes can affect the system enough to hide the bug completely. Instrumentation is one of those changes, so after you’ve added instrumentation to a failing system, make it fail again to prove that Heisenberg isn’t biting you.

Guess Only to Focus the Search

“Quit Thinking and Look” doesn’t mean that you don’t ever make any guesses about what might be wrong. Guessing is a pretty good thing, especially if you understand the system. Your guesses may even be pretty close, but you should guess only to focus the search. You still have to confirm that your guess is correct by seeing the failure before you go about trying to fix the failure. In the video compression and motion estimation story, we guessed that motion estimation might not be working right, and therefore we started looking into the motion detection. We confirmed the guess when we waved left and right and saw just a few blue and green blocks. Then we guessed that the matching logic wasn’t working and looked at the calculations; our guess was disproved when we saw that the search algorithm was broken.

So don’t trust your guesses too much; often they’re way off and will lead you down the wrong path. If it turns out that careful instrumentation doesn’t confirm a particular guess, then it’s time to back up and guess again. (Or reconsult your Ouija board, or throw another dart at your “bug cause” dartboard—whatever your methodology may be. I recommend the use of Rule 4: “Divide and Conquer.”) Our senior engineer in the slave microprocessor story first looked for garbled data going into the memory, but he didn’t find it. Then he found repeated data and refocused his search on the host side of the microprocessor, which is where he found the double write pulse.

An exception: One reason for guessing in a particular way is that some problems are more likely than others or easier to fix than others, so you check those out first. In fact, when you make a particular guess because that problem is both very likely and easy to fix, that’s the one time you should try a fix without actually seeing the details of the failure. In an earlier example I mentioned turning on a switch and a light not coming on, and I suggested that the problem could be either a bad switch or a bad bulb. But it’s far more likely to be a bad bulb, and that’s easy to fix, so you just do it; if the new bulb works, you’re done. But I bet that even then you shake the old bulb, just to be sure there’s a broken filament rattling around inside.

War Story. A friend of mine has an in-sink hot water dispenser. It has an electric heater in it, and one day the water wasn’t coming out hot. He called up the service line and was told that it might be the internal fuse. So he went out and bought a fuse (a strange-looking six-inch wire) and, working in cramped conditions, managed with difficulty to replace the old fuse. Still no hot water. The problem turned out to be the circuit breaker, which took a few seconds to reset, including opening the breaker panel and finding the right breaker. Not only had my friend guessed the wrong solution, but he had guessed the one that was difficult to implement. He never told me how much the fuse cost. Images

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
