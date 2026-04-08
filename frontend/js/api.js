const API_BASE = 'http://localhost:8000/api';

async function fetchAPI(endpoint, options = {}) {
    const url = `${API_BASE}${endpoint}`;
    const config = {
        headers: {
            'Content-Type': 'application/json',
        },
        ...options,
    };
    
    if (config.body && typeof config.body === 'object') {
        config.body = JSON.stringify(config.body);
    }
    
    try {
        const response = await fetch(url, config);
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Erro na requisição');
        }
        return await response.json();
    } catch (error) {
        console.error('API Error:', error);
        throw error;
    }
}

const api = {
    questions: {
        create: (data) => fetchAPI('/questions', { method: 'POST', body: data }),
        getAll: (limit = 50, offset = 0, disciplineId = null) => {
            let url = `/questions?limit=${limit}&offset=${offset}`;
            if (disciplineId) url += `&discipline_id=${disciplineId}`;
            return fetchAPI(url);
        },
        getById: (id) => fetchAPI(`/questions/${id}`),
        submitAnswer: (data) => fetchAPI('/answers', { method: 'POST', body: data }),
        getStatistics: () => fetchAPI('/statistics'),
        getDisciplines: () => fetchAPI('/disciplines'),
        massification: (disciplineId, limit = 100) => {
            let url = `/massification?limit=${limit}`;
            if (disciplineId) url += `&discipline_id=${disciplineId}`;
            return fetchAPI(url);
        }
    },
    
    errorPatterns: {
        getAll: (limit = 50, disciplineId = null) => {
            let url = `/error-patterns?limit=${limit}`;
            if (disciplineId) url += `&discipline_id=${disciplineId}`;
            return fetchAPI(url);
        },
        getFrequent: (limit = 10) => fetchAPI(`/error-patterns/frequent?limit=${limit}`)
    },
    
    simulations: {
        start: (name, questionCount = 120) => 
            fetchAPI('/simulations', { 
                method: 'POST', 
                body: { name, question_count: questionCount } 
            }),
        submitAnswer: (data) => 
            fetchAPI('/simulations/answers', { method: 'POST', body: data }),
        complete: (simulationId) => 
            fetchAPI(`/simulations/${simulationId}/complete`, { method: 'POST' }),
        getResults: (simulationId) => 
            fetchAPI(`/simulations/${simulationId}/results`),
        getProbability: (simulationId) => 
            fetchAPI(`/simulations/${simulationId}/probability`),
        getEquilibrium: (simulationId) => 
            fetchAPI(`/simulations/${simulationId}/equilibrium`)
    },
    
    review: {
        createItem: (data) => fetchAPI('/review/items', { method: 'POST', body: data }),
        getItems: (reviewDate = null, keyword = null) => {
            let url = '/review/items';
            const params = [];
            if (reviewDate) params.push(`review_date=${reviewDate}`);
            if (keyword) params.push(`keyword=${keyword}`);
            if (params.length) url += '?' + params.join('&');
            return fetchAPI(url);
        },
        markReviewed: (itemId) => 
            fetchAPI(`/review/items/${itemId}`, { method: 'PATCH' }),
        getUpcoming: (days = 7) => fetchAPI(`/review/upcoming?days=${days}`),
        searchByKeyword: (keyword, disciplineId = null) => 
            fetchAPI('/review/search', { 
                method: 'POST', 
                body: { keyword, discipline_id: disciplineId } 
            }),
        getKeywords: () => fetchAPI('/review/keywords')
    }
};

window.api = api;