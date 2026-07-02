/** @odoo-module **/
import { registry } from "@web/core/registry";
import { Component, onMounted, useRef, xml } from "@odoo/owl";
import { rpc } from "@web/core/network/rpc";

/**
 * Library Books Carousel Snippet Widget
 *
 * Targets: section.s_library_books div.dynamic_snippet_blog
 * Fetches books via JSON-RPC from /library/books and renders
 * a Bootstrap carousel with 4 books per slide.
 */
export class LibraryBooksSnippet extends Component {
    static template = xml`<t/>`;  // no OWL template needed; we manipulate the DOM directly

    setup() {
        this.rootEl = useRef("root");
        onMounted(async () => {
            await this._loadAndRender();
        });
    }

    async _loadAndRender() {
        let books = [];
        try {
            books = await rpc("/library/books");
        } catch (e) {
            console.error("Library snippet: failed to load books", e);
            return;
        }

        // Split books into groups of 4 for carousel slides
        const chunks = [];
        for (let i = 0; i < books.length; i += 4) {
            chunks.push(books.slice(i, i + 4));
        }

        const container = document.querySelector(".dynamic_snippet_blog #courosel");
        if (!container || !chunks.length) return;

        container.innerHTML = this._renderCarousel(chunks);

        // Activate Bootstrap carousel
        if (window.bootstrap && window.bootstrap.Carousel) {
            const carouselEl = document.getElementById("bookCarousel");
            if (carouselEl) new window.bootstrap.Carousel(carouselEl, { interval: 3500 });
        }
    }

    _renderCarousel(chunks) {
        const slides = chunks.map((chunk, idx) => {
            const cards = chunk.map(book => `
                <div class="col-lg-3 col-md-6 mb-4">
                    <div class="card h-100 shadow-sm border-0 rounded-3">
                        <img src="${book.image}" class="card-img-top"
                             style="height:220px;object-fit:cover;"
                             alt="${this._esc(book.name)}"
                             onerror="this.style.display='none'"/>
                        <div class="card-body">
                            <h5 class="card-title fw-bold">${this._esc(book.name)}</h5>
                            <p class="text-muted small mb-1">
                                <i class="fa fa-user me-1"></i>${this._esc(book.author || 'Unknown')}
                            </p>
                            <p class="fw-semibold mb-2">₹ ${book.price || 0}</p>
                            <span class="badge ${book.status === 'Available' ? 'bg-success' : 'bg-danger'}">
                                ${this._esc(book.status || '')}
                            </span>
                        </div>
                    </div>
                </div>`).join('');

            return `
                <div class="carousel-item ${idx === 0 ? 'active' : ''}">
                    <div class="row">${cards}</div>
                </div>`;
        }).join('');

        return `
            <div id="bookCarousel" class="carousel slide" data-bs-ride="carousel">
                <div class="carousel-inner">${slides}</div>
                <button class="carousel-control-prev" type="button"
                        data-bs-target="#bookCarousel" data-bs-slide="prev">
                    <span class="carousel-control-prev-icon"></span>
                </button>
                <button class="carousel-control-next" type="button"
                        data-bs-target="#bookCarousel" data-bs-slide="next">
                    <span class="carousel-control-next-icon"></span>
                </button>
            </div>`;
    }

    /** Simple HTML escape to prevent XSS */
    _esc(str) {
        return String(str || '')
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;');
    }
}

// Public widget registration for the website frontend
registry.category("public.interactions").add(
    "library_management_website.LibraryBooksSnippet",
    {
        selector: ".dynamic_snippet_blog",
        Handler: class {
            constructor(el) { this.el = el; }
            async start() {
                const snippet = new LibraryBooksSnippet();
                await snippet._loadAndRender.call({
                    _renderCarousel: snippet._renderCarousel.bind(snippet),
                    _esc: snippet._esc.bind(snippet),
                });
            }
            destroy() {}
        },
    }
);
