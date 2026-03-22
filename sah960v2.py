import random
import matplotlib.pyplot as plt

# Standardna pozicija
STANDARD = ['R1', 'N1', 'B1', 'Q', 'K', 'B2', 'N2', 'R2']

FIGURES = ['R1', 'R2', 'N1', 'N2', 'B1', 'B2', 'Q', 'K']


# =========================
# 1. Generisanje jedinke
# =========================
def create_individual():
    individual = FIGURES[:]
    random.shuffle(individual)
    return individual

def is_valid_individual(individual):
    """Provera da li jedinka zadovoljava SVA obavezna ograničenja"""
    king_pos = individual.index('K')
    rooks = [i for i, x in enumerate(individual) if x.startswith('R')]
    bishops = [i for i, x in enumerate(individual) if x.startswith('B')]
    
    # MORA biti između topova
    if not (min(rooks) < king_pos < max(rooks)):
        return False
    
    # Lovci MORAJU biti na različitim bojama
    if bishops[0] % 2 == bishops[1] % 2:
        return False
    
    # Kralj ne sme na ivicu
    if king_pos in [0, 7]:
        return False
    
    return True

def repair_individual(individual):
    """Popravi jedinku da zadovoljava ograničenja"""
    ind = individual[:]
    
    # Fiksaj lovce na različite boje
    bishops = [i for i, x in enumerate(ind) if x.startswith('B')]
    if bishops[0] % 2 == bishops[1] % 2:
        # Swap jedan lovac sa nekom figurom
        for i in range(8):
            if i % 2 != bishops[0] % 2 and not ind[i].startswith('B'):
                ind[bishops[1]], ind[i] = ind[i], ind[bishops[1]]
                break
    
    # Slično za kralja između topova...
    rooks = [i for i, x in enumerate(ind) if x.startswith('R')]
    king_pos = ind.index('K')
    if not (min(rooks) < king_pos < max(rooks)):
        # Pomeri kralja između topova
        for i in range(min(rooks) + 1, max(rooks)):
            if not ind[i].startswith('R') and not ind[i].startswith('K'):
                ind[king_pos], ind[i] = ind[i], ind[king_pos]
                break
    return ind

# =========================
# 2. Generisanje populacije
# =========================
def create_population(size):
    return [create_individual() for _ in range(size)]


# =========================
# 3. Fitness funkcija
# =========================
def fitness(individual):
    # NOVI KRITERIJUM: Što različitije od standarda, to bolje!
    difference_score = sum(1 for i in range(8) if individual[i] != STANDARD[i])
    
    penalty = 0

    # Pozicije figura
    king_pos = individual.index('K')
    rook_positions = [i for i, x in enumerate(individual) if x.startswith('R')]
    bishop_positions = [i for i, x in enumerate(individual) if x.startswith('B')]

    # Ograničenje 1: kralj između topova
    if not (min(rook_positions) < king_pos < max(rook_positions)):
        penalty += 10

    # Ograničenje 2: lovci na različitim bojama
    if bishop_positions[0] % 2 == bishop_positions[1] % 2:
        penalty += 10

    # Ograničenje 3: kralj nije na ivici
    if king_pos == 0 or king_pos == 7:
        penalty += 10

    return difference_score - penalty


# =========================
# 4. Turnir selekcija
# =========================
def tournament_selection(population, k=3):
    selected = random.sample(population, k)
    selected.sort(key=lambda x: fitness(x), reverse=True)
    return selected[0]


# =========================
# 5. Order Crossover (OX)
# =========================
def order_crossover(parent1, parent2):
    size = len(parent1)
    child = [None] * size

    start, end = sorted(random.sample(range(size), 2))

    # Kopiramo segment
    child[start:end] = parent1[start:end]

    # Popunjavamo ostatak
    p2_index = 0
    for i in range(size):
        if child[i] is None:
            while parent2[p2_index] in child:
                p2_index += 1
            child[i] = parent2[p2_index]

    return child


# =========================
# 6. Mutacija (swap)
# =========================
def mutate(individual, mutation_rate=0.1):
    if random.random() < mutation_rate:
        i, j = random.sample(range(8), 2)
        individual[i], individual[j] = individual[j], individual[i]
    return individual

def adaptive_mutation(individual, generation, max_gen):
    """Veća mutacija na početku, manja na kraju"""
    adaptive_rate = 0.3 * (1 - generation/max_gen) + 0.05
    return mutate(individual, adaptive_rate)

# =========================
# 7. Genetski algoritam
# =========================
def genetic_algorithm(pop_size=100, generations=500,
                      crossover_rate=0.8, mutation_rate=0.1):

    population = create_population(pop_size)
    best_fitness_history = []

    for generation in range(generations):

        new_population = []

        elite_size = int(pop_size * 0.1)  # Čuvaj 10% najboljih
        elite = sorted(population, key=fitness, reverse=True)[:elite_size]
        for _ in range(pop_size - elite_size):
            parent1 = tournament_selection(population)
            parent2 = tournament_selection(population)

            if random.random() < crossover_rate:
                child = order_crossover(parent1, parent2)
            else:
                child = parent1[:]

            child = adaptive_mutation(child, generation, generations)
            child = repair_individual(child)
            new_population.append(child)

        population = elite + new_population

        best_individual = max(population, key=lambda x: fitness(x))
        best_fitness = fitness(best_individual)
        best_fitness_history.append(best_fitness)

        if best_fitness >= 8:  # Maksimalna razlika od standarda
            print(f"Pronađeno optimalno rešenje u generaciji {generation}!")
            break
    
    # Ili ako nema napretka:
        if len(best_fitness_history) > 50:
            if best_fitness_history[-1] == best_fitness_history[-50]:
                print(f"Stagnacija! Zaustavljam se...")
                break

    return best_individual, best_fitness_history, population

def calculate_diversity(population):
    """Koliko su jedinke različite?"""
    unique_inds = len(set(tuple(ind) for ind in population))
    return unique_inds / len(population)

def print_solution_details(individual):
    print("\n" + "="*50)
    print("NAJBOLJE REŠENJE:")
    print("="*50)
    print("\nPozicija figura:")
    for i, fig in enumerate(individual):
        col = chr(ord('a') + i)
        print(f"  {col}1: {fig}")
    
    print(f"\nFitness: {fitness(individual)}")
    print(f"Validno: {'DA' if is_valid_individual(individual) else 'NE'}")
    
    # Provera ograničenja
    king_pos = individual.index('K')
    print(f"\nKralj na poziciji: {chr(ord('a') + king_pos)}1")
    print(f"Između topova: {min([i for i,x in enumerate(individual) if x.startswith('R')]) < king_pos < max([i for i,x in enumerate(individual) if x.startswith('R')])}")

# =========================
# 8. Pokretanje
# =========================
if __name__ == "__main__":

    best_solution, fitness_history, final_population = genetic_algorithm()

    # Koristi detaljni ispis
    print_solution_details(best_solution)
    
    # Statistika populacije
    num_valid = sum(1 for ind in final_population if is_valid_individual(ind))
    diversity = calculate_diversity(final_population)
    print(f"\n STATISTIKA FINALNE POPULACIJE:")
    print(f"  - Validnih rešenja: {num_valid}/{len(final_population)}")
    print(f"  - Diversitet: {diversity:.2%}")
    print(f"  - Prosečan fitness: {sum(fitness(ind) for ind in final_population) / len(final_population):.2f}")
    print(f"  - Broj generacija: {len(fitness_history)}")
    
    # Vizualizacija
    plt.figure(figsize=(15, 4))
    
    # ===========================================
    # Subplot 1: Fitness kroz generacije - POPRAVLJENO!
    # ===========================================
    plt.subplot(1, 3, 1)
    
    if len(fitness_history) <= 3:
        # Za kratku istoriju (1-3 generacije), koristi bar chart
        generations = range(len(fitness_history))
        plt.bar(generations, fitness_history, color='blue', alpha=0.7, edgecolor='black')
        plt.xticks(generations, [str(i) for i in generations])
        for i, val in enumerate(fitness_history):
            plt.text(i, val + 0.2, f'{val:.1f}', ha='center', fontweight='bold')
    else:
        # Za normalnu istoriju, koristi linijski grafik
        plt.plot(fitness_history, linewidth=2, color='blue', marker='o', markersize=4)
    
    plt.title("Fitness kroz generacije", fontsize=12, fontweight='bold')
    plt.xlabel("Generacija")
    plt.ylabel("Fitness")
    plt.grid(True, alpha=0.3)
    
    # Dinamički postavi y-axis da bude čitljiv
    if len(fitness_history) > 0:
        y_min = min(fitness_history) - 1 if min(fitness_history) > 0 else min(fitness_history)
        y_max = max(fitness_history) + 1
        plt.ylim([y_min, y_max])
    
    # ===========================================
    # Subplot 2: Distribucija fitnessa
    # ===========================================
    plt.subplot(1, 3, 2)
    fitness_values = [fitness(ind) for ind in final_population]
    plt.hist(fitness_values, bins=20, color='green', edgecolor='black', alpha=0.7)
    plt.title("Distribucija fitnessa", fontsize=12, fontweight='bold')
    plt.xlabel("Fitness vrednost")
    plt.ylabel("Broj jedinki")
    plt.axvline(x=8, color='red', linestyle='--', linewidth=2, label='Optimum (8)')
    
    # Dodaj i prosek
    avg_fitness = sum(fitness_values) / len(fitness_values)
    plt.axvline(x=avg_fitness, color='orange', linestyle=':', linewidth=2, 
                label=f'Prosek ({avg_fitness:.1f})')
    plt.legend()
    plt.grid(True, alpha=0.3, axis='y')
    
    # ===========================================
    # Subplot 3: Šahovska tabla - POBOLJŠANO!
    # ===========================================
    plt.subplot(1, 3, 3)
    ax = plt.gca()
    
    # Nacrtaj tablu
    for i in range(8):
        for j in range(1):
            # Šahovska šema boja (crno-bela)
            color = 'dimgray' if i % 2 == 0 else 'whitesmoke'
            square = plt.Rectangle((i, 0), 1, 1, facecolor=color, edgecolor='black', linewidth=2)
            ax.add_patch(square)
            
            # Dodaj figuru sa lepšim fontom
            fig_name = best_solution[i]
            text_color = 'white' if i % 2 == 0 else 'black'
            plt.text(i + 0.5, 0.5, fig_name, ha='center', va='center', 
                    fontsize=12, fontweight='bold', color=text_color,
                    bbox=dict(boxstyle='round,pad=0.3', facecolor='none', edgecolor='none'))
    
    ax.set_xlim(0, 8)
    ax.set_ylim(0, 1)
    ax.set_aspect('equal')
    ax.set_xticks([i + 0.5 for i in range(8)])
    ax.set_xticklabels(['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h'], fontweight='bold')
    ax.set_yticks([])
    
    # Dodaj naslov sa fitness-om
    title_text = f"Najbolje rešenje - Chess960\nFitness: {fitness(best_solution)}, Validno: {'DA' if is_valid_individual(best_solution) else 'NE'}"
    plt.title(title_text, fontsize=11, fontweight='bold')
    
    plt.tight_layout()
    plt.show()