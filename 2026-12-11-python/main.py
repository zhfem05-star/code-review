"""결제 대사(reconciliation) 리포트.

사용법: python main.py <orders.csv> <settlements.jsonl>
python main.py order.csv settlements.jsonl
"""
import sys
import logging
import json

from pathlib import Path
from datetime import datetime

def load_orders(path):
    """orders.csv를 읽어 (orders, valid_count, invalid_count)를 돌려준다.

    orders: {order_id: (amount, status)} — 같은 order_id는 뒤의 유효 행이 덮어쓴다.
    """
    
    default_status = {
        "PAID": 1, 
        "CANCELLED": 1
        }
    
    orders = {}
    valid_count = 0
    invalid_count = 0
    
    with open(path, encoding = "utf-8") as f:
        header_ = next(f)
        for line in f: # 한 줄마다 split
            list_ = list(line.strip().split(','))
            if len(list_) != 4:
                logging.error("컬럼 수가 맞지 않음")
                invalid_count += 1
                continue
                
            order_id, amount, status, created_at = list_
            
            # TODO: 형식 체크
            try:
                amount = int(amount)
            
            except ValueError:
                logging.error(f"csv: amount가 int가 아님: {amount}")
                invalid_count += 1
                continue
            
            try:
                if default_status[status]:
                    pass
                
            except KeyError:
                logging.error(f"csv: 기존 status가 아님: {status}")
                invalid_count += 1
                continue
            
            try:
                created_at = datetime.strptime(created_at, "%Y-%m-%dT%H:%M:%S")
                
            except ValueError:
                logging.error(f"csv: create_at이 형식에 맞지않음: {created_at}")
                invalid_count += 1
                continue
            
            orders[order_id] = (amount, status)
            valid_count += 1
            
    return (orders, valid_count, invalid_count)


def load_settlements(path):
    """settlements.jsonl을 읽어 (settled, valid_count, invalid_count)를 돌려준다.

    settled: {order_id: 정산 금액 합계}
    """
    settled = {}
    valid_count = 0
    invalid_count = 0
    
    # TODO: 파일 연 다음 순차적으로 돌면서 체크 -> 합산
    
    with open(path, encoding= "utf-8") as f:
        for line in f:
            line = line.strip()
            if not line: # 빈 줄
                invalid_count += 1
                continue
            
            try:
                record = json.loads(line)
                
            except json.JSONDecodeError:
                logging.error(f"json 형식이 아님 {line}")
                invalid_count += 1
                continue
            
            try:
                amount = int(record["amount"])
            
            except ValueError:
                logging.error(f"json: amount가 int가 아님")
                invalid_count += 1
                continue
            
            try:
                settled_at = datetime.strptime(record["settled_at"], "%Y-%m-%dT%H:%M:%S")
                
            except ValueError:
                logging.error(f"json: settled_at이 형식에 맞지않음: {settled_at}")
                invalid_count += 1
                continue
            
            key = record["order_id"]
            
            if key in settled: # 키 에러나니까 따로 빼서 in으로 확인
                settled[key] += amount
            
            else:
                settled[key] = amount
            
            # if settled[record["order_id"]]: # 이미 키에러가 if 단에서 남
            #     settled[record["order_id"]] += amount
            
            # else:
            #     settled[record["order_id"]] = amount
                
            valid_count += 1
    
    return (settled, valid_count, invalid_count)

def classify(orders, settled):
    """분류별 건수(counts)와 DETAILS에 찍을 목록(details, 정렬 완료)을 돌려준다."""
    # TODO: counts는 list, details는 key 4개를 갖는 dict로 주기
    # left join 느낌으로 구현. orders를 왼쪽 테이블로 하자
    
    counts = []
    details = {}
    miss_mc = 0
    
    
    orders_dict = orders[0]
    orders_valid = orders[1]
    invalid_orders = orders[2]
    
    settlements_dict = settled[0]
    settlements_valid = settled[1]
    invalid_settlements = settled[2]
    
    for key in orders:
        
        
    
    
    raise NotImplementedError
    return counts, details


def print_report(order_counts, settlement_counts, counts, details):
    """요구사항의 출력 형식대로 표준 출력에 쓴다."""
    # TODO: SUMMARY 출력
    print("SUMMARY")
    
    
    # TODO: DETAILS 출력
    raise NotImplementedError


def main(argv):
    if len(argv) != 3:
        print("usage: python main.py <orders.csv> <settlements.jsonl>", file=sys.stderr)
        return 1
    # TODO: 파일 없음 처리(종료 코드 1) 포함    
    csv_ = Path(argv[1])
    jsonl_ = Path(argv[2])
    if not csv_.is_file():
        logging.error("csv 파일이 없음")
        return 1
    
    elif csv_.suffix != ".csv":
        logging.error("확장자가 csv가 아님")
        return 1
    
    if not jsonl_.is_file():
        logging.error("jsonl 파일이 없음")
        return 1
    
    elif jsonl_.suffix != ".jsonl":
        logging.error("확장자가 jsonl이 아님")
        return 1
    
    # print(load_orders(csv_))
    print(load_settlements(jsonl_))
    
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
