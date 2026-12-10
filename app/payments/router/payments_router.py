import os 
from dotenv import load_dotenv
from app.database import get_db
from sqlalchemy.orm import Session
from fastapi.templating import Jinja2Templates
from app.utility.auth_utility import require_customer, require_owner
from fastapi import APIRouter, Depends, Header, Request
from app.payments.schema.payments_schema import GetPaymentHistoryFiltersSchema, CanteenPaymentsRequestSchema
from app.payments.schema.payments_schema import (
    CreatePaymentRequestSchema, VerifyPaymentRequestSchema, RefundRequestSchema
)
from app.payments.service.payments_service import (
    create_payment_service, get_payment_service, payment_webhook_service, verify_payment_service, 
    get_payment_history_service, create_refund_service, refund_webhook_service, canteen_payments_history
)


load_dotenv()
payment_router = APIRouter()
template = Jinja2Templates(directory="app/payments/templates")


@payment_router.post('/payment/create')
def create_payment(body:CreatePaymentRequestSchema,
                   db:Session = Depends(get_db),
                   user=Depends(require_customer)
                   ):
    response_data = create_payment_service(body,db,user)
    return response_data

@payment_router.post('/payment/verify')
def verify_payment(body:VerifyPaymentRequestSchema,
                   db:Session=Depends(get_db),
                   ):
    response_data = verify_payment_service(body, db)
    return response_data

@payment_router.post('/webhook/payment')
async def payment_webhook(request:Request,
                    x_razorpay_signature: str = Header(),
                    x_razorpay_event_id : str = Header(),
                    db:Session=Depends(get_db)
                    ):
    await payment_webhook_service(request, x_razorpay_signature, x_razorpay_event_id, db)
    return {"success":True}

@payment_router.get('/payment/history')
def get_payment_history(db:Session=Depends(get_db),
                        user=Depends(require_customer),
                        params: GetPaymentHistoryFiltersSchema = Depends()
                        ):
    response_data = get_payment_history_service(db,user,params)
    return response_data

@payment_router.get('/payment/{id:int}')
def get_payment(id:int,
                db:Session=Depends(get_db),
                user=Depends(require_customer)
                ):
    response_data = get_payment_service(id, db, user)
    return response_data

@payment_router.post('/refund/create')
def create_refund(
        body : RefundRequestSchema,
        db: Session=Depends(get_db),
        user = Depends(require_customer)
        ):
    response_data = create_refund_service(body, db, user)
    return response_data
    
@payment_router.post('/webhook/refund')
async def refund_webhook(
        request: Request,
        x_razorpay_signature: str = Header(),
        x_razorpay_event_id : str = Header(),
        db:Session=Depends(get_db)
        ):
    response_data = await refund_webhook_service(request, x_razorpay_signature, x_razorpay_event_id, db)
    return response_data

@payment_router.post('/canteen/payments/')
def canteen_payments(
    body:CanteenPaymentsRequestSchema,
    db:Session=Depends(get_db), 
    user= Depends(require_owner)
):
    response_data = canteen_payments_history(body,db, user)
    return response_data


#temp routers below don not commit/ifcommited for testing reomve after this module fininshed
@payment_router.get('/temp/login')
def temp_login(request:Request):
    return template.TemplateResponse(request=request,
                                     name='login.html',
                                     )
     
@payment_router.get('/payment/checkout')
def checkout_payment(reqeust:Request):
    return template.TemplateResponse(request=reqeust,
                                     name='index.html',
                                     context={"key_id":os.getenv("RAZORPAY_KEY_ID")})
    
@payment_router.get('/payment/success')
def successful_payment(request:Request):
    return template.TemplateResponse(request=request,
                                     name='success.html')