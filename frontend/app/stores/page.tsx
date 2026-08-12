import Image from "next/image";
import Link from "next/link";
import Navbar from "@/components/layout/Navbar";
import Footer from "@/components/layout/Footer";

const STORES = [
  { name:"Myntra",   desc:"India's leading fashion destination for premium brands, ethnic wear, and trend-setting western styles.", tags:["LUXE","ETHNIC","FOOTWEAR"],   url:"https://www.myntra.com" },
  { name:"AJIO",     desc:"Exclusive boutique collections, indie aesthetics, and high-street international fashion labels.",        tags:["INDIE","GLOBAL","SNEAKERS"],  url:"https://www.ajio.com" },
  { name:"Amazon",   desc:"A vast catalog of wardrobe essentials, everyday fashion, and accessible global accessories.",           tags:["BASICS","WATCHES","SPORTS"],  url:"https://www.amazon.in/fashion" },
  { name:"Flipkart", desc:"Diverse fashion marketplace featuring regional favourites, celeb-endorsed brands, and value picks.",    tags:["ETHNIC","GEN Z","JEWELRY"],   url:"https://www.flipkart.com/clothing-and-accessories" },
  { name:"Meesho",   desc:"Hyper-local fashion trends and affordable couture directly from manufacturers to your wardrobe.",       tags:["SAREES","CASUAL","BAGS"],     url:"https://www.meesho.com" },
  { name:"Suggest",  desc:"Want to see your favourite brand here? Let us know and we'll integrate their inventory.", tags:[], url:"#", isSuggest: true },
];

export default function StoresPage() {
  return (
    <div className="bg-background text-on-surface min-h-screen flex flex-col">
      <Navbar />
      <main className="flex-grow pt-32 pb-20 px-5 md:px-16 max-w-[1440px] mx-auto w-full">
        <section className="mb-16">
          <h1 className="font-display-lg text-[40px] md:text-[64px] text-primary mb-4">Partner Ecosystem</h1>
          <p className="font-body-lg text-on-surface-variant max-w-2xl">Seamlessly try on and shop curated collections from our elite network of retail partners. Our AI Stylist bridges the gap between your digital measurements and global fashion inventories.</p>
        </section>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {STORES.map((store) => (
            store.isSuggest ? (
              <div key={store.name} className="border-2 border-dashed border-outline-variant/30 p-8 rounded-xl flex flex-col justify-center items-center text-center opacity-60 hover:opacity-80 transition-opacity">
                <span className="material-symbols-outlined text-4xl mb-4 text-primary">add_circle</span>
                <p className="font-headline-md text-primary mb-2">Suggest a Store</p>
                <p className="text-on-surface-variant text-sm">{store.desc}</p>
              </div>
            ) : (
              <div key={store.name} className="glass-panel p-8 rounded-xl flex flex-col h-full hover:border-secondary/40 hover:shadow-[0_0_30px_rgba(182,166,255,0.1)] hover:-translate-y-1 transition-all duration-400">
                <div className="flex justify-between items-start mb-6">
                  <span className="font-display-lg text-headline-md text-primary tracking-tight">{store.name}</span>
                  <span className="material-symbols-outlined text-secondary" style={{fontVariationSettings:"'FILL' 1"}}>verified</span>
                </div>
                <p className="text-on-surface-variant mb-6 flex-grow text-sm leading-relaxed">{store.desc}</p>
                <div className="mb-8">
                  <p className="font-label-caps text-label-caps text-secondary mb-3">FEATURED CATEGORIES</p>
                  <div className="flex flex-wrap gap-2">
                    {store.tags.map((tag) => (
                      <span key={tag} className="px-3 py-1 rounded-full bg-surface-variant text-primary text-sm font-label-caps">{tag}</span>
                    ))}
                  </div>
                </div>
                <a href={store.url} target="_blank" rel="noopener noreferrer"
                  className="flex items-center justify-between group py-3 px-4 rounded-lg bg-secondary text-on-secondary font-label-caps text-label-caps hover:bg-secondary-fixed transition-all">
                  SHOP NOW
                  <span className="material-symbols-outlined group-hover:translate-x-1 transition-transform">arrow_forward</span>
                </a>
              </div>
            )
          ))}
        </div>

        {/* Banner */}
        <section className="mt-24 relative rounded-3xl overflow-hidden h-[400px] group">
          <div className="absolute inset-0 bg-cover bg-center transition-transform duration-700 group-hover:scale-105"
            style={{backgroundImage:"url('https://lh3.googleusercontent.com/aida-public/AB6AXuC8lSfm33tNtXPbu4yDUAxD8ahqwP5SC6jk24wMuRc3LUz3kRuEXtAl6-uJ3T6MjJbQVNBT49p4P0Pfzpg3tRYXWU5S7_hvqtdUrRH94c0atfE9PTGZj685lQEVZvifcUPa8VJLFQ96o9xX1gLPlYH5Vwg3S1M1zZKpf3WBluASqX-brWTSX362IEtrA-CEQwqw2ESEi1xBHggKP677nZ_OimE_WrlWOBDSua_qXM-L9wTu9vJ1NT3U2S2A_j5AczoPFw_f084_4zZa')"}} />
          <div className="absolute inset-0 bg-gradient-to-r from-background via-background/40 to-transparent" />
          <div className="absolute inset-0 flex flex-col justify-center p-12 max-w-xl">
            <span className="font-label-caps text-label-caps text-secondary mb-4 tracking-[0.2em]">SEASONAL EXCLUSIVE</span>
            <h2 className="font-display-lg text-[32px] md:text-headline-md text-primary mb-6">The AI Edit: Digital Streetwear</h2>
            <p className="text-on-surface mb-8 text-sm">Discover how our AI Stylist pairs the best of AJIO and Myntra to create your ultimate summer aesthetic.</p>
            <Link href="/catalog">
              <button className="w-fit px-8 py-3 bg-primary text-on-primary font-label-caps text-label-caps rounded-full hover:bg-white transition-colors">
                EXPLORE THE EDIT
              </button>
            </Link>
          </div>
        </section>

        <section className="mt-12 flex items-start gap-4 text-on-surface-variant/60 text-sm italic border-t border-outline-variant/20 pt-8">
          <span className="material-symbols-outlined text-sm shrink-0">info</span>
          <p>Affiliate Disclosure: POSHAAQ.AI participates in affiliate marketing programs. When you click on links and make a purchase, this can result in this site earning a commission. This does not affect the price you pay and helps us keep our AI Stylist free for everyone.</p>
        </section>
      </main>
      <Footer />
    </div>
  );
}
