from django.db import models
from decimal import Decimal

class LoyaltyManager:
    POINTS_PER_NIGHT = 100
    POINTS_PER_RUPEE = 1
    
    @staticmethod
    def calculate_points(booking):
        
        points = 0
        points += booking.nights * LoyaltyManager.POINTS_PER_NIGHT
        points += int(booking.total_price) * LoyaltyManager.POINTS_PER_RUPEE
        
        # Bonus points for suite rooms
        if booking.room.room_type == 'suite':
            points += 500
        elif booking.room.room_type == 'vip':
            points += 1000
        
        # Bonus for advance booking (7+ days)
        days_advanced = (booking.check_in - booking.created_at.date()).days
        if days_advanced >= 7:
            points += 300
        
        return points
    
    @staticmethod
    def get_membership_tier(total_spent):
        
        if total_spent >= 100000:
            return 'platinum', 'Platinum Member', 20
        elif total_spent >= 50000:
            return 'gold', 'Gold Member', 15
        elif total_spent >= 20000:
            return 'silver', 'Silver Member', 10
        else:
            return 'regular', 'Regular Member', 5
    
    @staticmethod
    def redeem_points(customer, points_to_redeem):
     
        if customer.membership_points >= points_to_redeem:
            discount = points_to_redeem / 100  # 100 points = 1 rupee discount
            customer.membership_points -= points_to_redeem
            customer.save()
            return discount
        return 0