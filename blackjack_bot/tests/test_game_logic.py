import unittest
import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from game_logic import Card, Hand, Deck

class TestBlackjackLogic(unittest.TestCase):
    def test_card_value(self):
        self.assertEqual(Card('2', '♠').value, 2)
        self.assertEqual(Card('10', '♠').value, 10)
        self.assertEqual(Card('J', '♠').value, 10)
        self.assertEqual(Card('Q', '♠').value, 10)
        self.assertEqual(Card('K', '♠').value, 10)
        self.assertEqual(Card('A', '♠').value, 11)

    def test_hand_value(self):
        hand = Hand()
        hand.add_card(Card('2', '♠'))
        hand.add_card(Card('3', '♠'))
        self.assertEqual(hand.value, 5)

    def test_ace_adjustment(self):
        hand = Hand()
        hand.add_card(Card('A', '♠'))
        hand.add_card(Card('K', '♠'))
        self.assertEqual(hand.value, 21)
        
        hand.add_card(Card('2', '♠'))
        # A(11) + K(10) + 2(2) = 23 -> A(1) + K(10) + 2(2) = 13
        self.assertEqual(hand.value, 13)

    def test_multiple_aces(self):
        hand = Hand()
        hand.add_card(Card('A', '♠'))
        hand.add_card(Card('A', '♥'))
        # 11 + 11 = 22 -> 11 + 1 = 12
        self.assertEqual(hand.value, 12)
        
        hand.add_card(Card('A', '♦'))
        # 12 + 11 = 23 -> 12 + 1 = 13
        self.assertEqual(hand.value, 13)

if __name__ == '__main__':
    unittest.main()
