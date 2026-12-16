- Open Banking
- CKKS

Privacy preserving
phân tích lịch sử giao dịch
multi bank

transaction

- số tiền đc gửi
- category
    - ăn: 1
    - đi chơi 2

giao dịch 1: 1 tr ăn uống
giao dịch 2: 1 ăn uống
1 -> ct_1
1 -> ct_2
ct1 != ct2

user muốn so sánh xem quý này có chi nhiều hơn quý trước kh

so sánh -> ckks kh làm đc

pk
sk
eval keys

provisionning

banks -> TPP -> user

pt1 + pt2 = pt3

eval_plus(ct1 + ct2, plus_key) = ct3

1. training -> w1 w2 (plantext)
2. tinh toan bang w1 w2 (plaintext) <-> (ciphertext -> plaintext)
