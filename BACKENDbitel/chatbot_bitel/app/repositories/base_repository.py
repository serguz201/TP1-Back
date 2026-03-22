# app/repositories/base_repository.py
from typing import TypeVar, Generic, Type, List, Optional
from sqlalchemy.orm import Session

T = TypeVar("T")


class BaseRepository(Generic[T]):
    """
    Repositorio genérico con operaciones CRUD base.
    Diagrama de clases → clase BaseRepository<T>
    Todos los repositorios heredan de esta clase.
    """

    def __init__(self, session: Session, model: Type[T]):
        self._session = session
        self._model = model

    def get_by_id(self, id: int) -> Optional[T]:
        return self._session.get(self._model, id)

    def get_all(self) -> List[T]:
        return self._session.query(self._model).all()

    def save(self, entity: T) -> T:
        self._session.add(entity)
        self._session.commit()
        self._session.refresh(entity)
        return entity

    def update(self, entity: T) -> T:
        self._session.commit()
        self._session.refresh(entity)
        return entity

    def delete(self, id: int) -> bool:
        entity = self.get_by_id(id)
        if entity:
            self._session.delete(entity)
            self._session.commit()
            return True
        return False
