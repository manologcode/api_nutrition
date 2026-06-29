from sqlalchemy import Column, Integer, String, Text, Boolean, ForeignKey, Index
from sqlalchemy.orm import relationship
from app.database import Base


class DishStep(Base):
    __tablename__ = "dish_steps"

    id = Column(Integer, primary_key=True, index=True)
    dish_id = Column(Integer, ForeignKey("dishes.id", ondelete="CASCADE"), nullable=False)
    step_order = Column(Integer, nullable=False)
    instruction = Column(Text, nullable=False)
    time_minutes = Column(Integer)
    cooking_type = Column(String(50))  # "traditional", "thermomix"
    is_critical = Column(Boolean, default=False)
    
    # Relationships
    dish = relationship("Dish", back_populates="steps")
    
    __table_args__ = (
        Index('idx_dish_steps_dish', 'dish_id'),
    )
