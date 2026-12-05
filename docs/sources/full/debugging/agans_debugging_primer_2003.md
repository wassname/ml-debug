# A Debugging Primer

David J. Agans

> Source: *Computerworld*, feature, 13 January 2003, https://www.computerworld.com/article/1336321/a-debugging-primer.html, fetched 2026-12-05. This is chapter 12, "All the Rules in One Story", from the book, published by Agans' publisher with permission. The closing credit is as printed.

> Bibliographic record: David J. Agans, *Debugging: The 9 Indispensable Rules for Finding Even the Most Elusive Software and Hardware Problems*, AMACOM, 2002, ISBN 978-0-8144-2678-4. The author's own site publishes [chapter 2](https://www.debuggingrules.com/Debugging_CH2.PDF) free.

---

## All the Rules in One Story

"You know my method. It is founded upon the observation of trifles."

— Sherlock Holmes, from *The Boscombe Valley Mystery*

**War Story.** Company T had a small device that sometimes refused to start up because a microprocessor couldn't properly read from a battery-backed-up memory.

Some units were worse than others, and a unit that failed one start-up could work the next time. This meant that the data in the memory was okay — the problem was reading it.

Engineer A attacked the problem and concluded that it was caused by data bus noise of some sort, since the memory was being read incorrectly. The system was a small circuit board containing memory and a battery-backup memory controller, which had been added to an existing main board. The connector between the boards had only two ground pins and one 5-volt pin, so to reduce the noise, the engineer added a thick ground wire between the boards. He also added a capacitor to supply a local reservoir of power on the small board. He wrote up an engineering change order, got it approved, and moved the fix into manufacturing.

Engineer B was called in when the first batch of fixed boards went through manufacturing, and many of them acted exactly the same as before.

Engineer B sat down at nine o'clock in the morning, hooked up a scope to the data lines, and watched what happened when the main board tried to access the memory. When the system failed, the data was not slightly corrupted by noise, but was all 1s. Looking to see what the read pulse looked like, he was astonished to find that there was no read pulse. Now, this is a major missing signal problem, not just noise. The microprocessor on the main board was reading and sending a read pulse up to the memory controller chip, but the read pulse was not coming out of the memory controller chip and going to the memory.

Engineer B quickly consulted the manual and saw that the memory controller chip's job is to prevent accesses (and therefore read pulses) to the memory when the power is not good. This looked promising, but it seemed that nothing was particularly amiss with the power at the time.

At 9:45, the engineer called the manufacturer of the chip and got an applications engineer, who said, "Oh, you probably have a diode between the 5-volt supply and the power supply of the chip; if you do that, it locks into what it thinks is bad power when 5 volts comes up." Sure enough, the design was exactly as the applications engineer had described. (Because the board had been added in later without changes to the main board, the chip maker's recommended design had been modified in what seemed at the time to be a perfectly reasonable way.)

Engineer B needed to attach another wire from the main board to bring in the raw 5 volts as the applications engineer suggested; when he did so, the system worked perfectly. He reversed the fix, saw it fail, put the fix back in, and tested it. It worked fine. Engineer B was done at quarter after ten, really done. (Well, with the fix. Writing up the engineering change order actually took longer than the debugging session.)

Let's review the rules on this one.

**1. Understand the System.** Engineer A never looked at the data book. Engineer B did, and while he couldn't figure out from the data book why the read pulse wasn't happening, he knew that the chip was the likely suspect, and therefore which vendor he should call. He also knew right away that no read pulse would cause the data to be all 1s.

**2. Make It Fail.** The fact that the system failed somewhat regularly made Engineer B's job easy. (It also made Engineer A look pretty bad.) Engineer B could see the 1s and the missing read pulse.

**3. Quit Thinking and Look.** Engineer A never looked at the data, which was all 1s, or the read pulse, which wasn't there. Either one would have quickly shown him that this was not a noise problem.

**4. Divide and Conquer.** Engineer B looked at the interface and found bad data. He then looked at the memory read pulse and saw that it was missing, so he moved upstream and found the microprocessor pulse going onto the board correctly. This located the misbehaving chip between the good read pulse and the missing one.

**5. Change One Thing at a Time.** While Engineer B suspected that the other engineer's changes had had no effect, he left them in while he tested –the systems were failing with the changes installed, so he tested with the changes installed.

**6. Keep an Audit Trail.** Engineer B found no information about why Engineer A thought the problem was noise, or the results of the tests he ran on his fix. Maybe Engineer A kept an audit trail, but he kept it to himself. Manufacturing did keep an audit trail; the trouble reports gave perfect evidence that the data in the memory was not bad, since it could sometimes work without reloading the memory. This allowed Engineer B to concentrate on the read function and find the bad data and missing read pulse quickly. The manufacturing test results also clearly showed that the noise fix was not the answer. Engineer B wrote down everything, including the name of the chip vendor's helpful applications engineer.

**7. Check the Plug.** The chip was acting funny. Engineer B saw no reason for that, and he knew that enough chips were failing that it probably wasn't a bad chip. He questioned whether it was being used correctly, and sure enough, it was a subtle power supply issue.

**8. Get a Fresh View.** But he didn't know if it was being used incorrectly. So he asked an expert. The expert did know, and told Engineer B in a moment.

**9. If You Didn't Fix It, It Ain't Fixed.** Engineer A obviously didn't test his fix very well, since it didn't work. That embarrassing failure gave Engineer B a really good reason to make sure his fix worked before he wrote his engineering change order.

*Excerpted from Debugging: The 9 Indispensable Rules for Finding Even the Most Elusive Software and Hardware Problems, by David J. Agans. Copyright: 2002 David J. Agans. Published by Amacom Books, a division of the American Management Association, New York. Used with permission. All rights reserved.*
