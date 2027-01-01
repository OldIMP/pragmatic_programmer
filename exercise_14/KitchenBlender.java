/// It has ten speed settings (`0` means off). You can't operate it empty, and you can change the
/// speed only one unit at a time (that is, from 0 to 1, and from 1 to 2, not from 0 to 2).
///
/// The pre-, post-conditions & invariants are expressed in
/// [JML](https://www.cs.ucf.edu/~leavens/JML/index.shtml)
interface KitchenBlender {
  // @ public invariant getSpeed() >= 0 && getSpeed() < 10;
  // @ public invariant getSpeed() > 0 ==> isFull();
  // @ public invariant !isFull() ==> getSpeed() == 0;

  // @ ensures \result >= 0 && \result < 10;
  // @ ensures !isFull() ==> \result == 0;
  int getSpeed();

  // @ requires x >= 0 && x < 10;
  // @ requires x > 0 ==> isFull();
  // @ requires Math.abs(getSpeed() - x) <= 1;
  // @ ensures getSpeed() == x;
  void setSpeed(int x);

  // @ ensures getSpeed() > 0 ==> \result == true;
  boolean isFull();

  // @ requires !isFull();
  // @ ensures isFull();
  void fill();
;
  // `requires isFull()` is IMHO unnecessary, since it's idempotent.
  // @ requires getSpeed() == 0;
  // @ ensures !isFull();
  void empty();
}
