from fetch import fetch_stores
import time
if __name__ == '__main__':
    st=time.time()
    print('Starting Burger King store scraper...')
    fetch_stores()
    print(time.time()-st)
