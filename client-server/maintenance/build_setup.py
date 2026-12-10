"""
Build-time setup script for Render.
1. Creates all DB tables (runs create_app which calls init_db)
2. Seeds the database from the CSV dataset
Run from client-server/: python maintenance/build_setup.py
"""
import sys
import os

# Make sure we can import from app/
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

print("=== Step 1: Initializing database tables ===")
from app.app import create_app
from app.database import db

app = create_app()
with app.app_context():
    db.create_all()
    print("✅ All tables created.")

print("\n=== Step 2: Seeding database from CSV ===")
# Now run the seed logic inline (same as seed_db.py but inside app context)
import csv
import json

HERE     = os.path.dirname(os.path.abspath(__file__))
ROOT     = os.path.dirname(HERE)
CSV_PATH = os.path.join(ROOT, 'datasets', 'dataset_with_all_image_path.csv')

if not os.path.exists(CSV_PATH):
    print(f"ERROR: CSV not found at {CSV_PATH}")
    sys.exit(1)

with app.app_context():
    from app.models import Place, Hotel, Restaurant, Event

    # Wipe existing seeded data
    Place.query.filter(Place.source.in_(['dataset', None, ''])).delete(synchronize_session=False)
    Hotel.query.filter(Hotel.source.in_(['dataset', None, ''])).delete(synchronize_session=False)
    Restaurant.query.filter(Restaurant.source.in_(['dataset', None, ''])).delete(synchronize_session=False)
    Event.query.delete(synchronize_session=False)
    db.session.commit()
    print("Cleared old dataset rows.")

    def coord(s):
        try:    return float(s.replace('\u00b0', '').strip()) if s else None
        except: return None

    def rating_from_hotels(row):
        vals = []
        for i in range(1, 4):
            s = row.get(f'hotel_rating_approx_{i}', '').strip()
            if s and s.upper() not in ('NO', ''):
                try: vals.append(float(s))
                except: pass
        return round(sum(vals)/len(vals), 1) if vals else 4.0

    SKIP = {'', 'no', 'n/a', 'none'}
    places_n = hotels_n = restaurants_n = events_n = 0

    with open(CSV_PATH, encoding='utf-8') as f:
        for row in csv.DictReader(f):
            name = row.get('destination', '').strip()
            if not name:
                continue

            imgs = [i.strip() for i in row.get('destination_image_path', '').split(';') if i.strip()]

            place = Place(
                name=name,
                location=row.get('district', '').strip(),
                province=row.get('province', '').strip(),
                type=row.get('main_category', '').strip(),
                description=row.get('description', '').strip(),
                tags=row.get('tags', '').strip(),
                image_url=imgs[0] if imgs else None,
                all_images=json.dumps(imgs) if imgs else None,
                latitude=coord(row.get('latitude')),
                longitude=coord(row.get('longitude')),
                best_season=row.get('best_season', '').strip(),
                activities=row.get('activities', '').strip(),
                difficulty_level=row.get('difficulty_level', '').strip(),
                accessibility=row.get('accessibility', '').strip(),
                transportation=row.get('transportation', '').strip(),
                rating=rating_from_hotels(row),
                status='approved',
                source='dataset',
            )
            db.session.add(place)
            db.session.flush()  # get place.id
            places_n += 1

            for i in range(1, 4):
                hname = row.get(f'hotel_name_{i}', '').strip()
                if not hname or hname.lower() in SKIP:
                    continue
                hr = row.get(f'hotel_rating_approx_{i}', '').strip()
                try:    hrating = float(hr)
                except: hrating = 4.0
                hprice = row.get(f'hotel_price_{i}', '').strip() or 'Price not available'
                if hprice.lower() in SKIP: hprice = 'Price not available'
                himgs = [x.strip() for x in row.get(f'hotel{i}_image_path', '').split(';') if x.strip()]
                hotel = Hotel(
                    name=hname,
                    location=row.get(f'hotel_location_{i}', '').strip(),
                    description=row.get(f'hotel_review_short_{i}', '').strip(),
                    rating=hrating,
                    price_range=hprice,
                    place_id=place.id,
                    image_url=himgs[0] if himgs else None,
                    all_images=json.dumps(himgs) if himgs else None,
                    status='approved',
                    source='dataset',
                )
                db.session.add(hotel)
                hotels_n += 1

            for i in range(1, 4):
                rname = row.get(f'restaurant_name_{i}', '').strip()
                if not rname or rname.lower() in SKIP:
                    continue
                rr = row.get(f'restaurant_rating_{i}', '').strip()
                try:    rrating = float(rr)
                except: rrating = 4.0
                rprice = row.get(f'restaurant_price_range_{i}', '').strip() or 'Price not available'
                if rprice.lower() in SKIP: rprice = 'Price not available'
                rimgs = [x.strip() for x in row.get(f'restaurant{i}_image_path', '').split(';') if x.strip()]
                restaurant = Restaurant(
                    name=rname,
                    location=row.get(f'restaurant_location_name_{i}', '').strip(),
                    rating=rrating,
                    price_range=rprice,
                    place_id=place.id,
                    image_url=rimgs[0] if rimgs else None,
                    all_images=json.dumps(rimgs) if rimgs else None,
                    status='approved',
                    source='dataset',
                )
                db.session.add(restaurant)
                restaurants_n += 1

            ename = row.get('event_name', '').strip()
            if ename and ename.lower() not in SKIP:
                event = Event(
                    name=ename,
                    venue=row.get('event_venue', '').strip(),
                    month_season=row.get('event_month_season', '').strip(),
                    event_type=row.get('event_type', '').strip(),
                    description=row.get('event_description', '').strip(),
                    place_id=place.id,
                )
                db.session.add(event)
                events_n += 1

            if places_n % 200 == 0:
                db.session.commit()
                print(f"  {places_n} places loaded...")

    db.session.commit()

print(f"\n✅ Done!")
print(f"  Places      : {places_n}")
print(f"  Hotels      : {hotels_n}")
print(f"  Restaurants : {restaurants_n}")
print(f"  Events      : {events_n}")
