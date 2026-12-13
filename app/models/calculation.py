import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Float, JSON, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from app.database import Base


class Calculation(Base):
    __tablename__ = "calculations"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()), index=True)
    type = Column(String(30), nullable=False)
    inputs = Column(JSON, nullable=False)
    result = Column(Float, nullable=False)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    user = relationship("User", back_populates="calculations")

    __mapper_args__ = {
        "polymorphic_identity": "calculation",
        "polymorphic_on": type,
    }

    def get_result(self) -> float:
        raise NotImplementedError("Subclasses must implement get_result()")

    @classmethod
    def create(cls, calc_type: str, inputs: list[float], user_id: str) -> "Calculation":
        normalized = calc_type.strip().lower()
        mapping = {
            "add": AddCalculation,
            "sub": SubCalculation,
            "multiply": MultiplyCalculation,
            "divide": DivideCalculation,
            "power": PowerCalculation,
            "modulus": ModulusCalculation,
        }
        subclass = mapping.get(normalized)
        if not subclass:
            raise ValueError(f"Unsupported calculation type: {calc_type}")
        instance = subclass(type=normalized, inputs=inputs, user_id=user_id)
        instance.result = instance.get_result()
        return instance


class AddCalculation(Calculation):
    __mapper_args__ = {"polymorphic_identity": "add"}

    def get_result(self) -> float:
        return float(sum(self.inputs))


class SubCalculation(Calculation):
    __mapper_args__ = {"polymorphic_identity": "sub"}

    def get_result(self) -> float:
        res = self.inputs[0]
        for val in self.inputs[1:]:
            res -= val
        return float(res)


class MultiplyCalculation(Calculation):
    __mapper_args__ = {"polymorphic_identity": "multiply"}

    def get_result(self) -> float:
        res = 1.0
        for val in self.inputs:
            res *= val
        return float(res)


class DivideCalculation(Calculation):
    __mapper_args__ = {"polymorphic_identity": "divide"}

    def get_result(self) -> float:
        res = self.inputs[0]
        for val in self.inputs[1:]:
            if val == 0:
                raise ValueError("Division by zero is not allowed")
            res /= val
        return float(res)


class PowerCalculation(Calculation):
    __mapper_args__ = {"polymorphic_identity": "power"}

    def get_result(self) -> float:
        res = self.inputs[0]
        for val in self.inputs[1:]:
            res = res ** val
        return float(res)


class ModulusCalculation(Calculation):
    __mapper_args__ = {"polymorphic_identity": "modulus"}

    def get_result(self) -> float:
        res = self.inputs[0]
        for val in self.inputs[1:]:
            if val == 0:
                raise ValueError("Modulus by zero is not allowed")
            res %= val
        return float(res)
