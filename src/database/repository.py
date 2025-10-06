from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from .models import Base, Category, Product


class DatabaseRepository:
    def __init__(self, db_url='sqlite:///bakery.db'):
        self.engine = create_engine(db_url)
        Base.metadata.create_all(self.engine)
        self.Session = sessionmaker(bind=self.engine)

        self.add_sample_data()

    def get_session(self):
        return self.Session()

    def get_all_categories(self):
        session = self.get_session()
        categories = session.query(Category).all()
        session.close()
        return categories

    def get_category_by_id(self, category_id):
        session = self.get_session()
        category = session.query(Category).filter(Category.id == category_id).first()
        session.close()
        return category

    def get_products_by_category(self, category_id):
        session = self.get_session()
        products = session.query(Product).filter(Product.category_id == category_id).all()
        session.close()
        return products

    def get_product_by_id(self, product_id):
        session = self.get_session()
        product = session.query(Product).filter(Product.id == product_id).first()
        session.close()
        return product

    def add_sample_data(self):
        session = self.get_session()

        if session.query(Category).count() > 0:
            session.close()
            return

        categories = [
            Category(name="Торты", description="Праздничные и повседневные торты"),
            Category(name="Пироги", description="Сладкие и фруктовые пироги"),
            Category(name="Печенье", description="Домашнее печенье"),
            Category(name="Пирожные", description="Изящные пирожные")
        ]

        for category in categories:
            session.add(category)

        session.commit()

        products = [
            Product(name="Торт Наполеон", description="Классический торт с заварным кремом", price=1200, category_id=1),
            Product(name="Торт Красный бархат", description="Яркий торт с сырным кремом", price=1500, category_id=1),
            Product(name="Торт Медовик", description="Нежный медовый торт", price=1100, category_id=1),

            Product(name="Яблочный пирог", description="Пирог с яблочной начинкой", price=450, category_id=2),
            Product(name="Вишневый пирог", description="Пирог с вишневой начинкой", price=480, category_id=2),

            Product(name="Шоколадное печенье", description="Мягкое печенье с шоколадом", price=250, category_id=3),
            Product(name="Овсяное печенье", description="Полезное печенье с овсянкой", price=200, category_id=3),
            Product(name="Имбирное печенье", description="Ароматное печенье с имбирем", price=280, category_id=3),

            Product(name="Эклеры", description="Нежные заварные пирожные", price=120, category_id=4),
            Product(name="Макаруны", description="Французское пирожное", price=150, category_id=4)
        ]

        for product in products:
            session.add(product)

        session.commit()
        session.close()