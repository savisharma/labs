import json
import queue
import random
from typing import List


class Message:
    def __init__(self, content):
        # Store the content as a JSON string internally to ensure immutability
        # of the stored representation, but expose the decoded value through
        # the read-only `content` property so equality checks like
        # `received[0].content == "Hello from m0"` work as expected.
        self._json = json.dumps(content)
        self.len = len(self._json)

    def __str__(self):
        # Show a human-friendly string. Use the decoded content for display.
        c = self.content
        if isinstance(c, str):
            return c
        try:
            return json.dumps(c)
        except (TypeError, ValueError):
            return str(c)

    def get_content(self):
        # Return the decoded content (same as `content` property).
        return json.loads(self._json)

    def _content(self):
        # Expose the decoded JSON value while keeping the internal JSON
        # representation immutable.
        return json.loads(self._json)

    # Use the built-in property() function instead of the @property decorator
    content = property(_content)

    def json_content(self):
        # If callers need the raw immutable JSON string, expose it here.
        return self._json


class MessageQueue(queue.SimpleQueue[Message]):
    pass


class Transport:
    def __init__(self, in_queue: MessageQueue, out_queue: MessageQueue, r: random.Random):
        self.in_queue = in_queue
        self.out_queue = out_queue

    def deliver(self, t: float):
        # use the time parameter to ensure replayability
        while not self.in_queue.empty():
            msg = self.in_queue.get()
            print("Delivering message at time {}: {}".format(t, msg))
            self.out_queue.put(msg)


class UnreliableTransport(Transport):
    """
    Unreliable transport that simulates network conditions:
    - Message delays (random delay within a range)
    - Message drops (probabilistic packet loss)
    """

    def __init__(self, in_queue: MessageQueue, out_queue: MessageQueue, r: random.Random):
        super().__init__(in_queue, out_queue, r)
        self.r = r
        self.min_delay = 0.0
        self.max_delay = 0.0
        self.drop_rate = 0.0
        self.buffered_messages = []  # List of (delivery_time, message) tuples

    def set_random_generator(self, r: random.Random):
        """Set the random number generator for reproducibility"""
        self.r = r

    def set_drop_rate(self, drop_rate: float):
        """Set the probability of dropping a message (0.0 to 1.0)"""
        self.drop_rate = drop_rate

    def set_delay(self, min_delay: float, max_delay: float):
        """Set the range of random delays for message delivery"""
        self.min_delay = min_delay
        self.max_delay = max_delay

    def deliver(self, t: float):
        """
        Deliver messages with delays and drops.

        Process:
        1. Pull new messages from in_queue
        2. Decide whether to drop each message
        3. Add surviving messages to buffer with delivery time
        4. Deliver buffered messages whose time has come
        """
        # Process new incoming messages
        while not self.in_queue.empty():
            msg = self.in_queue.get()

            # Decide whether to drop this message
            if self.r.random() < self.drop_rate:
                print(f"Dropping message at time {t}: {msg}")
                continue  # Message is lost

            # Calculate random delay for this message
            delay = self.r.uniform(self.min_delay, self.max_delay)
            delivery_time = t + delay

            # Add to buffer with delivery time
            self.buffered_messages.append((delivery_time, msg))

        # Deliver messages whose time has come
        # We need to check all buffered messages and deliver those ready
        remaining_messages = []
        for delivery_time, msg in self.buffered_messages:
            if t >= delivery_time:
                # Time to deliver this message
                print(f"Delivering message at time {t}: {msg}")
                self.out_queue.put(msg)
            else:
                # Not ready yet, keep in buffer
                remaining_messages.append((delivery_time, msg))

        # Update buffer with only the messages that haven't been delivered yet
        self.buffered_messages = remaining_messages

class Messenger:
    def __init__(self, own_id, num_out: int):
        self.own_id = own_id
        self.in_queue = MessageQueue()
        self.out_queues = {i: MessageQueue() for i in range(num_out)}

    def send(self, destination, msg: Message): # TODO: Maybe add from and to fields to Message?
        assert (destination in self.out_queues)
        self.out_queues[destination].put(msg)
        print("Messenger {} sending message to {}: {}".format(self.own_id, destination, msg))

    def has_message(self) -> bool:
        return not self.in_queue.empty()

    def receive(self) -> List[Message]:
        msgs = []
        while not self.in_queue.empty():
            print("Messenger {} received message".format(self.own_id))
            msgs.append(self.in_queue.get())
        return msgs




        # main
if __name__ == "__main__":
    # Create two messengers
    m0 = Messenger(own_id=0, num_out=2)
    m1 = Messenger(own_id=1, num_out=2)

    # Create messages
    msg1 = Message("Hello from m0")
    msg2 = Message("Another message")

    # m0 sends messages to m1 (destination = 1)
    m0.send(1, msg1)
    m0.send(1, msg2)

    # Simulate network delivery:
    # move messages from m0.out_queues[1] to m1.in_queue
    while not m0.out_queues[1].empty():
        m1.in_queue.put(m0.out_queues[1].get())

    # Check receive logic
    assert m1.has_message()

    received = m1.receive()
    print(received[0].content)
    

    assert len(received) == 2
    assert received[0].content == "Hello from m0"
    assert received[1].content == "Another message"

    assert not m1.has_message()

    print("✅ Messenger tests passed successfully.")



