# ==============================================================================
# PHÂN TÍCH LỖI VÀ CÁCH KHẮC PHỤC (VDCB2 - Session 10)
# ==============================================================================
# 1. Hành vi lỗi: Sử dụng phương thức `.one()` để truy vấn.
#    - Hậu quả: Khi truyền `order_id` không tồn tại, hệ thống ném ra ngoại lệ 
#      `NoResultFound`, gây crash (lỗi 500) và làm lộ Stack Trace bảo mật.
#    - Khắc phục: Thay thế bằng `.first()`. Nếu không tìm thấy bản ghi (trả về 
#      `None`), chủ động bắt lỗi và raise `HTTPException` với mã 404 Not Found.
#
# 2. Hành vi lỗi: Khởi tạo Session thủ công nhưng không đóng (close).
#    - Hậu quả: Không giải phóng kết nối sau khi xử lý xong, gây rò rỉ 
#      (leak) Connection Pool, có thể làm treo Database khi tải cao.
#    - Khắc phục: Quản lý Session bằng Dependency Injection (`Depends`) 
#      kết hợp khối `try...finally` để FastAPI tự động dọn dẹp.
# ==============================================================================

from fastapi import FastAPI, status, HTTPException, Depends
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker, Session

DATABASE_URL = "mysql+pymysql://root:password@localhost:3306/ecommerce_db"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class OrderModel(Base):
    __tablename__ = "orders"
    id = Column(Integer, primary_key=True)
    customer_name = Column(String(100))
    total_price = Column(Integer)

app = FastAPI()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/orders/{order_id}")
def get_order_detail(order_id: int, db: Session = Depends(get_db)):
    order = db.query(OrderModel).filter(OrderModel.id == order_id).first()
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
        
    return {
        "id": order.id, 
        "customer": order.customer_name
    }